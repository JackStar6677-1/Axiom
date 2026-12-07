use rand::rngs::StdRng;
use rand::{Rng, SeedableRng};
use rand_distr::Normal;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::f64::consts::PI;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NexusConfig {
    pub nx: usize,
    pub dx: f64,
    pub dt: f64,
    pub n_steps: usize,
    pub c_a: f64,
    pub m_a: f64,
    pub c_b: f64,
    pub m_b: f64,
    pub epsilon: f64,
    pub noise_std: f64,
    pub seed: u64,
    pub drive_freq: f64,
    pub drive_amp: f64,
    pub b_initial_amp: f64,
    pub b_initial_k: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NexusResult {
    pub stability_bound_satisfied: bool,
    pub initial_joint_energy: f64,
    pub final_joint_energy: f64,
    pub max_relative_energy_drift: f64,
    pub transfer_entropy_b_to_a_bits: f64,
    pub mutual_information_bits: f64,
    pub sector_b_energy_final: f64,
    pub sector_b_energy_peak: f64,
    pub probe_a_noisy: Vec<f64>,
    pub probe_a_clean: Vec<f64>,
    pub probe_b_hidden: Vec<f64>,
}

fn quantize_series(vals: &[f64], bins: usize) -> Vec<usize> {
    if vals.is_empty() {
        return vec![];
    }
    let min_v = vals.iter().cloned().fold(f64::INFINITY, f64::min);
    let max_v = vals.iter().cloned().fold(f64::NEG_INFINITY, f64::max);
    let span = (max_v - min_v).max(1e-12);
    vals.iter()
        .map(|&v| {
            let idx = (((v - min_v) / span) * (bins as f64 - 1e-9)).floor() as usize;
            idx.min(bins - 1)
        })
        .collect()
}

/// Schreiber Transfer Entropy T_{B -> A} in bits:
/// T_{B -> A} = sum p(a_{t+1}, a_t, b_t) * log2( p(a_{t+1} | a_t, b_t) / p(a_{t+1} | a_t) )
pub fn compute_transfer_entropy_bits(source_b: &[f64], target_a: &[f64], bins: usize) -> f64 {
    let n = source_b.len().min(target_a.len());
    if n < 10 {
        return 0.0;
    }
    let qb = quantize_series(&source_b[..n], bins);
    let qa = quantize_series(&target_a[..n], bins);

    let mut c_aab: HashMap<(usize, usize, usize), usize> = HashMap::new();
    let mut c_aa: HashMap<(usize, usize), usize> = HashMap::new();
    let mut c_ab: HashMap<(usize, usize), usize> = HashMap::new();
    let mut c_a: HashMap<usize, usize> = HashMap::new();

    let count = n - 1;
    for t in 0..count {
        let a_next = qa[t + 1];
        let a_curr = qa[t];
        let b_curr = qb[t];
        *c_aab.entry((a_next, a_curr, b_curr)).or_insert(0) += 1;
        *c_aa.entry((a_next, a_curr)).or_insert(0) += 1;
        *c_ab.entry((a_curr, b_curr)).or_insert(0) += 1;
        *c_a.entry(a_curr).or_insert(0) += 1;
    }

    let total = count as f64;
    let mut te = 0.0_f64;
    for (&(a_next, a_curr, b_curr), &cnt) in &c_aab {
        let p_aab = cnt as f64 / total;
        let p_a_next_given_ab = cnt as f64 / (*c_ab.get(&(a_curr, b_curr)).unwrap_or(&1) as f64);
        let p_a_next_given_a =
            (*c_aa.get(&(a_next, a_curr)).unwrap_or(&0) as f64) / (*c_a.get(&a_curr).unwrap_or(&1) as f64);
        if p_a_next_given_ab > 0.0 && p_a_next_given_a > 0.0 {
            te += p_aab * (p_a_next_given_ab / p_a_next_given_a).log2();
        }
    }
    te.max(0.0)
}

pub fn compute_mutual_information_bits(x: &[f64], y: &[f64], bins: usize) -> f64 {
    let n = x.len().min(y.len());
    if n < 10 {
        return 0.0;
    }
    let qx = quantize_series(&x[..n], bins);
    let qy = quantize_series(&y[..n], bins);
    let mut c_xy: HashMap<(usize, usize), usize> = HashMap::new();
    let mut c_x: HashMap<usize, usize> = HashMap::new();
    let mut c_y: HashMap<usize, usize> = HashMap::new();
    for i in 0..n {
        *c_xy.entry((qx[i], qy[i])).or_insert(0) += 1;
        *c_x.entry(qx[i]).or_insert(0) += 1;
        *c_y.entry(qy[i]).or_insert(0) += 1;
    }
    let total = n as f64;
    let mut mi = 0.0_f64;
    for (&(ix, iy), &cnt) in &c_xy {
        let p_xy = cnt as f64 / total;
        let p_x = *c_x.get(&ix).unwrap_or(&1) as f64 / total;
        let p_y = *c_y.get(&iy).unwrap_or(&1) as f64 / total;
        mi += p_xy * (p_xy / (p_x * p_y)).log2();
    }
    mi.max(0.0)
}

pub fn run_nexus(cfg: &NexusConfig) -> NexusResult {
    let n = cfg.nx.max(32);
    let dx = cfg.dx;
    let dt = cfg.dt;
    let length = n as f64 * dx;

    let ma2 = cfg.m_a * cfg.m_a;
    let mb2 = cfg.m_b * cfg.m_b;
    let ca2 = cfg.c_a * cfg.c_a;
    let cb2 = cfg.c_b * cfg.c_b;
    let eps = cfg.epsilon;
    let stability_bound_satisfied = (eps * eps) < (ma2 * mb2);

    let mut phi_a = vec![0.0_f64; n];
    let mut pi_a = vec![0.0_f64; n];
    let mut phi_b = vec![0.0_f64; n];
    let mut pi_b = vec![0.0_f64; n];

    // Initialize Sector A with small thermal/background excitation and Sector B with coherent mode k_b
    let mut rng = StdRng::seed_from_u64(cfg.seed);
    let thermal = Normal::new(0.0, 0.01).unwrap();
    for i in 0..n {
        let x = i as f64 * dx;
        let k_mode = 2.0 * PI * cfg.b_initial_k / length;
        phi_b[i] = cfg.b_initial_amp * (k_mode * x).cos();
        phi_a[i] = rng.sample(thermal);
        pi_a[i] = rng.sample(thermal);
    }

    let joint_energy = |pa: &[f64], va: &[f64], pb: &[f64], vb: &[f64]| -> f64 {
        let mut e = 0.0_f64;
        for i in 0..n {
            let next = (i + 1) % n;
            let ga = (pa[next] - pa[i]) / dx;
            let gb = (pb[next] - pb[i]) / dx;
            let ea = 0.5 * va[i] * va[i] + 0.5 * ca2 * ga * ga + 0.5 * ma2 * pa[i] * pa[i];
            let eb = 0.5 * vb[i] * vb[i] + 0.5 * cb2 * gb * gb + 0.5 * mb2 * pb[i] * pb[i];
            let eint = eps * pa[i] * pb[i];
            e += (ea + eb + eint) * dx;
        }
        e
    };

    let sector_b_energy = |pb: &[f64], vb: &[f64]| -> f64 {
        let mut e = 0.0_f64;
        for i in 0..n {
            let next = (i + 1) % n;
            let gb = (pb[next] - pb[i]) / dx;
            e += (0.5 * vb[i] * vb[i] + 0.5 * cb2 * gb * gb + 0.5 * mb2 * pb[i] * pb[i]) * dx;
        }
        e
    };

    let initial_joint_energy = joint_energy(&phi_a, &pi_a, &phi_b, &pi_b).abs().max(1e-18);
    let mut max_rel_drift = 0.0_f64;

    let mut probe_a_noisy = Vec::with_capacity(cfg.n_steps);
    let mut probe_a_clean = Vec::with_capacity(cfg.n_steps);
    let mut probe_b_hidden = Vec::with_capacity(cfg.n_steps);
    let obs_noise = Normal::new(0.0, cfg.noise_std.max(1e-12)).unwrap();

    let probe_idx = n / 2;
    let drive_idx = n / 4;
    let inv_dx2 = 1.0 / (dx * dx);
    let mut sector_b_energy_peak = sector_b_energy(&phi_b, &pi_b);

    let mut fa = vec![0.0_f64; n];
    let mut fb = vec![0.0_f64; n];

    let compute_forces = |pa: &[f64], pb: &[f64], t_now: f64, out_a: &mut [f64], out_b: &mut [f64]| {
        for i in 0..n {
            let left = (i + n - 1) % n;
            let right = (i + 1) % n;
            let lap_a = (pa[right] - 2.0 * pa[i] + pa[left]) * inv_dx2;
            let lap_b = (pb[right] - 2.0 * pb[i] + pb[left]) * inv_dx2;
            let drive = if cfg.drive_amp != 0.0 && i == drive_idx {
                cfg.drive_amp * (cfg.drive_freq * t_now).cos()
            } else {
                0.0
            };
            out_a[i] = ca2 * lap_a - ma2 * pa[i] - eps * pb[i] + drive;
            out_b[i] = cb2 * lap_b - mb2 * pb[i] - eps * pa[i];
        }
    };

    // Velocity-Verlet symplectic step
    compute_forces(&phi_a, &phi_b, 0.0, &mut fa, &mut fb);
    for step in 0..cfg.n_steps {
        let t_next = (step + 1) as f64 * dt;
        for i in 0..n {
            pi_a[i] += 0.5 * dt * fa[i];
            pi_b[i] += 0.5 * dt * fb[i];
            phi_a[i] += dt * pi_a[i];
            phi_b[i] += dt * pi_b[i];
        }
        compute_forces(&phi_a, &phi_b, t_next, &mut fa, &mut fb);
        for i in 0..n {
            pi_a[i] += 0.5 * dt * fa[i];
            pi_b[i] += 0.5 * dt * fb[i];
        }

        let clean = phi_a[probe_idx];
        let noisy = clean + if cfg.noise_std > 0.0 { rng.sample(obs_noise) } else { 0.0 };
        probe_a_clean.push(clean);
        probe_a_noisy.push(noisy);
        probe_b_hidden.push(phi_b[probe_idx]);

        if (step + 1) % 20 == 0 {
            let eb = sector_b_energy(&phi_b, &pi_b);
            if eb > sector_b_energy_peak {
                sector_b_energy_peak = eb;
            }
            if cfg.drive_amp == 0.0 {
                let e = joint_energy(&phi_a, &pi_a, &phi_b, &pi_b);
                let drift = (e - initial_joint_energy).abs() / initial_joint_energy;
                if drift > max_rel_drift {
                    max_rel_drift = drift;
                }
            }
        }
    }

    let final_joint_energy = joint_energy(&phi_a, &pi_a, &phi_b, &pi_b);
    let sector_b_energy_final = sector_b_energy(&phi_b, &pi_b);
    let transfer_entropy_b_to_a_bits = compute_transfer_entropy_bits(&probe_b_hidden, &probe_a_noisy, 6);
    let mutual_information_bits = compute_mutual_information_bits(&probe_b_hidden, &probe_a_noisy, 6);

    NexusResult {
        stability_bound_satisfied,
        initial_joint_energy,
        final_joint_energy,
        max_relative_energy_drift: max_rel_drift,
        transfer_entropy_b_to_a_bits,
        mutual_information_bits,
        sector_b_energy_final,
        sector_b_energy_peak,
        probe_a_noisy,
        probe_a_clean,
        probe_b_hidden,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_nexus_joint_energy_conservation_and_information_flow() {
        let cfg_coupled = NexusConfig {
            nx: 64,
            dx: 0.25,
            dt: 0.005,
            n_steps: 4800,
            c_a: 1.0,
            m_a: 1.0,
            c_b: 1.4,
            m_b: 1.8,
            epsilon: 0.35,
            noise_std: 0.005,
            seed: 7,
            drive_freq: 0.0,
            drive_amp: 0.0,
            b_initial_amp: 0.8,
            b_initial_k: 2.0,
        };
        let res_coupled = run_nexus(&cfg_coupled);
        assert!(res_coupled.stability_bound_satisfied);
        assert!(res_coupled.max_relative_energy_drift < 1e-4, "drift={}", res_coupled.max_relative_energy_drift);
        assert!(res_coupled.transfer_entropy_b_to_a_bits > 0.01);

        let mut cfg_null = cfg_coupled;
        cfg_null.epsilon = 0.0;
        let res_null = run_nexus(&cfg_null);
        assert!(res_coupled.mutual_information_bits > res_null.mutual_information_bits);
    }
}
