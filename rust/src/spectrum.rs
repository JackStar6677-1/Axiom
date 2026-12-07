use num_complex::Complex;
use rayon::prelude::*;
use rustfft::FftPlanner;
use serde::{Deserialize, Serialize};
use std::f64::consts::PI;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PsdResult {
    pub freqs_hz: Vec<f64>,
    pub psd: Vec<f64>,
    pub shannon_entropy_norm: f64,
    pub peak_freq_hz: f64,
    pub peak_snr: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DedriftHit {
    pub freq_mhz: f64,
    pub chan_idx: usize,
    pub drift_hz_s: f64,
    pub snr: f64,
    pub spectral_kurtosis: f64,
    pub channel_entropy: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DedriftOutput {
    pub n_time: usize,
    pub n_freq: usize,
    pub hits: Vec<DedriftHit>,
    pub global_median_sk: f64,
    pub max_snr: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct IqTestResult {
    pub carrier_freq_hz: f64,
    pub symbol_rate_hz: f64,
    pub evm_rms: f64,
    pub ber: f64,
    pub recovered_bits: usize,
}

fn median_in_place(vals: &mut [f64]) -> f64 {
    if vals.is_empty() {
        return 0.0;
    }
    vals.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
    let n = vals.len();
    if n % 2 == 1 {
        vals[n / 2]
    } else {
        0.5 * (vals[n / 2 - 1] + vals[n / 2])
    }
}

/// Compute Welch-averaged Hann-windowed Power Spectral Density and normalized Shannon spectral entropy.
pub fn compute_psd_and_metrics(signal: &[f64], sample_rate: f64, fft_size: usize) -> PsdResult {
    let n = fft_size.max(16);
    let step = (n / 2).max(1);
    let mut planner = FftPlanner::<f64>::new();
    let fft = planner.plan_fft_forward(n);

    let hann: Vec<f64> = (0..n)
        .map(|i| 0.5 * (1.0 - (2.0 * PI * i as f64 / (n as f64 - 1.0)).cos()))
        .collect();
    let norm_w: f64 = hann.iter().map(|w| w * w).sum();

    let n_bins = n / 2 + 1;
    let mut psd = vec![0.0_f64; n_bins];
    let mut segments = 0usize;

    let mut start = 0usize;
    while start + n <= signal.len() {
        let mut buf: Vec<Complex<f64>> = (0..n)
            .map(|i| Complex::new(signal[start + i] * hann[i], 0.0))
            .collect();
        fft.process(&mut buf);
        for k in 0..n_bins {
            let scale = if k == 0 || k == n / 2 { 1.0 } else { 2.0 };
            psd[k] += scale * buf[k].norm_sqr() / (sample_rate * norm_w);
        }
        segments += 1;
        start += step;
    }

    if segments == 0 && !signal.is_empty() {
        let mut buf = vec![Complex::new(0.0, 0.0); n];
        for (i, &v) in signal.iter().take(n).enumerate() {
            buf[i] = Complex::new(v * hann[i], 0.0);
        }
        fft.process(&mut buf);
        for k in 0..n_bins {
            let scale = if k == 0 || k == n / 2 { 1.0 } else { 2.0 };
            psd[k] = scale * buf[k].norm_sqr() / (sample_rate * norm_w.max(1.0));
        }
        segments = 1;
    }

    for v in &mut psd {
        *v /= segments.max(1) as f64;
    }

    let freqs_hz: Vec<f64> = (0..n_bins)
        .map(|k| k as f64 * sample_rate / n as f64)
        .collect();

    let total_p: f64 = psd.iter().sum::<f64>().max(1e-30);
    let mut entropy = 0.0_f64;
    for &p in &psd {
        let prob = (p / total_p).max(1e-30);
        entropy -= prob * prob.ln();
    }
    let shannon_entropy_norm = entropy / (n_bins as f64).ln().max(1.0);

    let mut psd_copy = psd.clone();
    let med = median_in_place(&mut psd_copy);
    let mut devs: Vec<f64> = psd.iter().map(|&x| (x - med).abs()).collect();
    let mad = median_in_place(&mut devs);
    let sigma = (1.4826 * mad).max(1e-18);

    let (peak_idx, &peak_val) = psd
        .iter()
        .enumerate()
        .max_by(|a, b| a.1.partial_cmp(b.1).unwrap_or(std::cmp::Ordering::Equal))
        .unwrap_or((0, &0.0));
    let peak_snr = (peak_val - med) / sigma;

    let peak_freq_hz = freqs_hz[peak_idx];

    PsdResult {
        freqs_hz,
        psd,
        shannon_entropy_norm,
        peak_freq_hz,
        peak_snr,
    }
}

/// Parallel Doppler de-drifting tree/line search with per-channel MAD normalization and Spectral Kurtosis.
#[allow(clippy::too_many_arguments)]
pub fn dedrift_search(
    waterfall: &[f32],
    n_time: usize,
    n_freq: usize,
    fch1_mhz: f64,
    foff_mhz: f64,
    tsamp_sec: f64,
    min_drift_hz_s: f64,
    max_drift_hz_s: f64,
    n_drift_steps: usize,
    top_k: usize,
    min_chan_sep: usize,
) -> DedriftOutput {
    assert_eq!(waterfall.len(), n_time * n_freq, "waterfall shape mismatch");
    if n_time < 2 || n_freq == 0 {
        return DedriftOutput {
            n_time,
            n_freq,
            hits: vec![],
            global_median_sk: 1.0,
            max_snr: 0.0,
        };
    }

    // Per-channel statistics: Spectral Kurtosis & normalized Z-score
    let mut sk_per_chan = vec![1.0_f64; n_freq];
    let mut entropy_per_chan = vec![1.0_f64; n_freq];

    // Estimate global noise floor across the waterfall using median + MAD of channel means
    // (or per-channel median/MAD when n_time >= 8, stabilized with global MAD floor).
    let mut all_vals: Vec<f64> = waterfall.iter().map(|&v| v as f64).collect();
    let global_med = median_in_place(&mut all_vals);
    let mut global_devs: Vec<f64> = waterfall
        .iter()
        .map(|&v| (v as f64 - global_med).abs())
        .collect();
    let global_mad = median_in_place(&mut global_devs);
    let global_sigma = (1.4826 * global_mad).max(1e-12);

    let mut z_grid = vec![0.0_f64; n_time * n_freq];
    let m = n_time as f64;
    let ln_m = m.ln().max(1.0);

    for f in 0..n_freq {
        let mut col = Vec::with_capacity(n_time);
        let mut sum_p = 0.0_f64;
        let mut sum_p2 = 0.0_f64;
        for t in 0..n_time {
            let p = waterfall[t * n_freq + f] as f64;
            col.push(p);
            sum_p += p;
            sum_p2 += p * p;
        }
        let mut col_sorted = col.clone();
        let ch_med = median_in_place(&mut col_sorted);
        let mut ch_devs: Vec<f64> = col.iter().map(|&x| (x - ch_med).abs()).collect();
        let ch_mad = median_in_place(&mut ch_devs);
        // Blend local MAD with global sigma to avoid small-M variance collapse
        let ch_sigma = (1.4826 * ch_mad).max(0.5 * global_sigma).max(1e-12);

        for t in 0..n_time {
            z_grid[t * n_freq + f] = (col[t] - global_med) / ch_sigma;
        }

        // Spectral Kurtosis SK = (M+1)/(M-1) * (M * sum(P^2) / (sum(P))^2 - 1)
        let denom = (sum_p * sum_p).max(1e-24);
        let sk = ((m + 1.0) / (m - 1.0)) * ((m * sum_p2) / denom - 1.0);
        sk_per_chan[f] = sk;

        let p_tot = sum_p.abs().max(1e-24);
        let mut h = 0.0_f64;
        for &p in &col {
            let prob = (p.abs() / p_tot).max(1e-24);
            h -= prob * prob.ln();
        }
        entropy_per_chan[f] = h / ln_m;
    }

    let mut sk_sorted = sk_per_chan.clone();
    let global_median_sk = median_in_place(&mut sk_sorted);

    let foff_hz = foff_mhz * 1.0e6;
    let steps = n_drift_steps.max(1);
    let drift_rates: Vec<f64> = if steps == 1 {
        vec![0.5 * (min_drift_hz_s + max_drift_hz_s)]
    } else {
        (0..steps)
            .map(|i| {
                min_drift_hz_s
                    + (max_drift_hz_s - min_drift_hz_s) * (i as f64 / (steps - 1) as f64)
            })
            .collect()
    };

    // For each channel, find best drift rate in parallel over drift rates
    let inv_sqrt_m = 1.0 / m.sqrt();
    let best_per_drift: Vec<(f64, Vec<f64>)> = drift_rates
        .par_iter()
        .map(|&drift| {
            let mut snr_row = vec![0.0_f64; n_freq];
            for f0 in 0..n_freq {
                let mut acc = 0.0_f64;
                let mut count = 0usize;
                for t in 0..n_time {
                    let df_hz = drift * (t as f64) * tsamp_sec;
                    let dchan = (df_hz / foff_hz).round() as isize;
                    let f_idx = f0 as isize + dchan;
                    if f_idx >= 0 && (f_idx as usize) < n_freq {
                        acc += z_grid[t * n_freq + (f_idx as usize)];
                        count += 1;
                    }
                }
                if count == n_time {
                    snr_row[f0] = acc * inv_sqrt_m;
                }
            }
            (drift, snr_row)
        })
        .collect();

    let mut chan_best_snr = vec![f64::NEG_INFINITY; n_freq];
    let mut chan_best_drift = vec![0.0_f64; n_freq];
    for (drift, row) in &best_per_drift {
        for f0 in 0..n_freq {
            if row[f0] > chan_best_snr[f0] {
                chan_best_snr[f0] = row[f0];
                chan_best_drift[f0] = *drift;
            }
        }
    }

    let mut ranked: Vec<(usize, f64, f64)> = (0..n_freq)
        .map(|f| (f, chan_best_snr[f], chan_best_drift[f]))
        .collect();
    ranked.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));

    let mut hits = Vec::new();
    for (chan, snr, drift) in ranked {
        if hits.len() >= top_k {
            break;
        }
        let too_close = hits
            .iter()
            .any(|h: &DedriftHit| h.chan_idx.abs_diff(chan) < min_chan_sep);
        if too_close {
            continue;
        }
        hits.push(DedriftHit {
            freq_mhz: fch1_mhz + (chan as f64) * foff_mhz,
            chan_idx: chan,
            drift_hz_s: drift,
            snr,
            spectral_kurtosis: sk_per_chan[chan],
            channel_entropy: entropy_per_chan[chan],
        });
    }

    let max_snr = hits.first().map(|h| h.snr).unwrap_or(0.0);

    DedriftOutput {
        n_time,
        n_freq,
        hits,
        global_median_sk,
        max_snr,
    }
}

/// Baseband BPSK I/Q modulation & matched-filter demodulation round-trip check for virtual SDR verification.
pub fn iq_modulate_demodulate(n_bits: usize, sps: usize, carrier_hz: f64, sample_rate: f64, noise_std: f64) -> IqTestResult {
    use rand::rngs::StdRng;
    use rand::{Rng, SeedableRng};
    use rand_distr::Normal;

    let mut rng = StdRng::seed_from_u64(42);
    let normal = Normal::new(0.0, noise_std.max(1e-9)).unwrap();

    let bits: Vec<u8> = (0..n_bits).map(|_| rng.gen_range(0..2)).collect();
    let total_samples = n_bits * sps;
    let mut rx_i = vec![0.0_f64; total_samples];
    let mut rx_q = vec![0.0_f64; total_samples];

    for (b_idx, &bit) in bits.iter().enumerate() {
        let sym = if bit == 1 { 1.0 } else { -1.0 };
        for s in 0..sps {
            let idx = b_idx * sps + s;
            let t = idx as f64 / sample_rate;
            let phase = 2.0 * PI * carrier_hz * t;
            let tx_i = sym * phase.cos();
            let tx_q = sym * phase.sin();
            rx_i[idx] = tx_i + rng.sample(normal);
            rx_q[idx] = tx_q + rng.sample(normal);
        }
    }

    let mut errors = 0usize;
    let mut evm_sum = 0.0_f64;
    for (b_idx, &bit) in bits.iter().enumerate() {
        let mut corr = 0.0_f64;
        for s in 0..sps {
            let idx = b_idx * sps + s;
            let t = idx as f64 / sample_rate;
            let phase = 2.0 * PI * carrier_hz * t;
            corr += rx_i[idx] * phase.cos() + rx_q[idx] * phase.sin();
        }
        let est = corr / sps as f64;
        let expected = if bit == 1 { 1.0 } else { -1.0 };
        evm_sum += (est - expected).powi(2);
        let decoded = if est >= 0.0 { 1 } else { 0 };
        if decoded != bit {
            errors += 1;
        }
    }

    IqTestResult {
        carrier_freq_hz: carrier_hz,
        symbol_rate_hz: sample_rate / sps as f64,
        evm_rms: (evm_sum / n_bits.max(1) as f64).sqrt(),
        ber: errors as f64 / n_bits.max(1) as f64,
        recovered_bits: n_bits - errors,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_psd_recovers_tone() {
        let fs = 2048.0;
        let f_tone = 256.0;
        let sig: Vec<f64> = (0..4096)
            .map(|i| (2.0 * PI * f_tone * (i as f64 / fs)).sin())
            .collect();
        let res = compute_psd_and_metrics(&sig, fs, 512);
        assert!((res.peak_freq_hz - f_tone).abs() < 4.5);
        assert!(res.peak_snr > 50.0);
        assert!(res.shannon_entropy_norm < 0.35);
    }

    #[test]
    fn test_dedrift_recovers_linear_doppler_signal() {
        use rand::rngs::StdRng;
        use rand::{Rng, SeedableRng};
        use rand_distr::Normal;

        let n_time = 16;
        let n_freq = 256;
        let fch1 = 8419.50;
        let foff = -2.7939677238464355e-6; // ~ -2.794 Hz/chan
        let tsamp = 18.253611008;
        let mut rng = StdRng::seed_from_u64(123);
        let norm = Normal::new(10.0, 1.0).unwrap();
        let mut wf: Vec<f32> = (0..n_time * n_freq).map(|_| rng.sample(norm) as f32).collect();

        let f0 = 128usize;
        let true_drift = -0.37; // Hz/s
        let foff_hz = foff * 1.0e6;
        for t in 0..n_time {
            let chan = (f0 as isize + ((true_drift * t as f64 * tsamp) / foff_hz).round() as isize) as usize;
            wf[t * n_freq + chan] += 8.0;
        }

        let out = dedrift_search(&wf, n_time, n_freq, fch1, foff, tsamp, -1.0, 1.0, 81, 3, 5);
        assert!(!out.hits.is_empty());
        let top = &out.hits[0];
        assert!(top.chan_idx.abs_diff(f0) <= 1);
        assert!((top.drift_hz_s - true_drift).abs() <= 0.06);
        assert!(top.snr > 20.0);
    }

    #[test]
    fn test_iq_roundtrip_low_ber() {
        let res = iq_modulate_demodulate(256, 16, 1000.0, 16000.0, 0.05);
        assert_eq!(res.ber, 0.0);
        assert!(res.evm_rms < 0.05);
    }
}
