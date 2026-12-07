"""End-to-end execution of PROJECT AXIOM Experiments EXP-001 through EXP-005."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pyarrow.parquet as pq
from scipy import signal
from sklearn.metrics import roc_auc_score

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from axiom.atlas import (
    fetch_all_datasets,
    load_gbt_waterfall_slice,
    load_ligo_strain,
)
from axiom.bios import (
    evaluate_three_observers,
    generate_planetary_benchmark,
    run_gray_scott_morphogenesis,
)
from axiom.bridge import find_repo_root, run_dedrift, run_iq_check
from axiom.continuum import run_continuum_suite
from axiom.cortex import AgnosticAnomalyEnsemble, AgnosticFeatureExtractor
from axiom.genesis import verify_genesis_physics
from axiom.nexus import run_portal_phase_diagram_and_bridge
from axiom.quantum import (
    simulate_dark_photon_portal,
    simulate_double_slit_complementarity,
    simulate_gjw_wormhole_channel,
)
from axiom.spectrum import (
    condition_gbt_bandpass,
    inject_synthetic_signal,
    whiten_and_bandpass_gw,
)


def run_exp_001(results_dir: Path, fig_dir: Path, seed: int = 20261207) -> dict[str, Any]:
    print("[EXP-001] Loading GBT Voyager 1 waterfall and running blind SETI benchmark...")
    # Stage 1: Calibration on Voyager 1 frequency band [8419.45, 8419.62] MHz
    wf_cal, meta_cal = load_gbt_waterfall_slice(freq_min_mhz=8419.45, freq_max_mhz=8419.62)
    wf_cal_cond, _ = condition_gbt_bandpass(wf_cal, dc_half_width=0, trim_edge_frac=0.0, median_kernel=513)
    cal_dedrift = run_dedrift(
        wf_cal_cond,
        fch1_mhz=meta_cal["fch1_mhz"],
        foff_mhz=meta_cal["foff_mhz"],
        tsamp_sec=meta_cal["tsamp_sec"],
        min_drift_hz_s=-1.5,
        max_drift_hz_s=1.5,
        n_drift_steps=121,
        top_k=5,
        min_chan_sep=16,
    )
    top_hit = cal_dedrift["hits"][0]

    # Stage 2: Extract clean off-signal GBT noise band [8418.20, 8419.10] MHz (away from Voyager 1)
    wf_bg, meta_bg = load_gbt_waterfall_slice(freq_min_mhz=8418.20, freq_max_mhz=8419.10)
    wf_bg_cond, _ = condition_gbt_bandpass(wf_bg, dc_half_width=0, trim_edge_frac=0.05, median_kernel=1025)

    win_w = 256
    n_avail = wf_bg_cond.shape[1] // win_w
    rng = np.random.default_rng(seed)
    windows = [wf_bg_cond[:, i * win_w : (i + 1) * win_w] for i in range(n_avail)]
    # Filter out any pre-existing strong RFI windows in the background pool
    clean_windows = []
    for w in windows:
        med = float(np.median(w))
        mad = float(np.median(np.abs(w - med)))
        zmax = float(np.max((w - med) / max(1.4826 * mad, 1e-6)))
        if zmax < 7.0:
            clean_windows.append(w)
    if len(clean_windows) < 160:
        clean_windows = windows[:160]
    rng.shuffle(clean_windows)

    train_bg = clean_windows[:80]
    test_ctrl = clean_windows[80:120]
    test_inj_base = clean_windows[120:160]

    extractor = AgnosticFeatureExtractor()
    x_train = np.vstack(
        [
            extractor.extract_patch_features(
                w, fch1_mhz=meta_bg["fch1_mhz"], foff_mhz=meta_bg["foff_mhz"], tsamp_sec=meta_bg["tsamp_sec"]
            )
            for w in train_bg
        ]
    )
    ensemble = AgnosticAnomalyEnsemble(random_state=seed).fit(x_train)

    families = ["drifting_narrowband", "sinusoidal_fm", "chirped_burst", "hidden_portal_comb"]
    y_true: list[int] = []
    cortex_scores: list[float] = []
    linear_scores: list[float] = []
    per_family: dict[str, dict[str, Any]] = {f: {"cortex_hits": 0, "linear_hits": 0, "n": 0} for f in families}

    # Evaluate 40 pure-noise controls
    x_ctrl = np.vstack(
        [
            extractor.extract_patch_features(
                w, fch1_mhz=meta_bg["fch1_mhz"], foff_mhz=meta_bg["foff_mhz"], tsamp_sec=meta_bg["tsamp_sec"]
            )
            for w in test_ctrl
        ]
    )
    ctrl_scores = ensemble.score(x_ctrl)
    ctrl_linear = x_ctrl[:, 8]  # peak_dedrift_snr
    for cs, ls in zip(ctrl_scores, ctrl_linear):
        y_true.append(0)
        cortex_scores.append(float(cs))
        linear_scores.append(float(ls))

    # Calibrate 95th-percentile control thresholds
    cortex_thresh = float(np.quantile(ctrl_scores, 0.95))
    linear_thresh = float(np.quantile(ctrl_linear, 0.95))

    # Evaluate 40 blind injected signals (10 per family, SNR 4.5..11.0)
    example_patches = {}
    for idx, base_w in enumerate(test_inj_base):
        fam = families[idx % len(families)]
        snr_t = float(rng.uniform(4.5, 11.0))
        mod_w, _truth = inject_synthetic_signal(
            base_w,
            tsamp_sec=meta_bg["tsamp_sec"],
            foff_hz=meta_bg["foff_mhz"] * 1.0e6,
            signal_family=fam,
            snr_target=snr_t,
            rng=rng,
        )
        if fam not in example_patches:
            example_patches[fam] = mod_w
        feat = extractor.extract_patch_features(
            mod_w, fch1_mhz=meta_bg["fch1_mhz"], foff_mhz=meta_bg["foff_mhz"], tsamp_sec=meta_bg["tsamp_sec"]
        )
        cs = float(ensemble.score(feat[None, :])[0])
        ls = float(feat[8])
        y_true.append(1)
        cortex_scores.append(cs)
        linear_scores.append(ls)
        per_family[fam]["n"] += 1
        if cs > cortex_thresh:
            per_family[fam]["cortex_hits"] += 1
        if ls > linear_thresh:
            per_family[fam]["linear_hits"] += 1

    for fam in families:
        n_f = max(per_family[fam]["n"], 1)
        per_family[fam]["cortex_recall_at_5pct_fpr"] = per_family[fam]["cortex_hits"] / n_f
        per_family[fam]["linear_recall_at_5pct_fpr"] = per_family[fam]["linear_hits"] / n_f

    cortex_auc = float(roc_auc_score(y_true, cortex_scores))
    linear_auc = float(roc_auc_score(y_true, linear_scores))
    iq_res = run_iq_check()

    # Plot EXP-001 figure
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    # Panel 1: Voyager 1 real waterfall zoomed around top hit
    hit_ch = int(top_hit["chan_idx"])
    lo_ch = max(0, hit_ch - 80)
    hi_ch = min(wf_cal_cond.shape[1], hit_ch + 80)
    axes[0].imshow(
        np.log10(np.maximum(wf_cal_cond[:, lo_ch:hi_ch], 1e-3)),
        aspect="auto",
        origin="lower",
        cmap="viridis",
    )
    axes[0].set_title(f"Real GBT Voyager 1 ({top_hit['freq_mhz']:.4f} MHz, SNR={top_hit['snr']:.1f})")
    axes[0].set_xlabel("Channel Offset")
    axes[0].set_ylabel("Time Integration")

    # Panel 2: Example unseen hidden_portal_comb blind injection
    axes[1].imshow(example_patches["hidden_portal_comb"], aspect="auto", origin="lower", cmap="magma")
    axes[1].set_title("Blind Injection: Hidden Portal Comb")
    axes[1].set_xlabel("Channel")
    axes[1].set_ylabel("Time Integration")

    # Panel 3: Recall at 5% FPR by signal family
    x_pos = np.arange(len(families))
    c_rec = [per_family[f]["cortex_recall_at_5pct_fpr"] for f in families]
    l_rec = [per_family[f]["linear_recall_at_5pct_fpr"] for f in families]
    axes[2].bar(x_pos - 0.18, c_rec, width=0.35, label=f"AXIOM Cortex (AUC={cortex_auc:.3f})", color="#1f77b4")
    axes[2].bar(x_pos + 0.18, l_rec, width=0.35, label=f"Linear Dedrift (AUC={linear_auc:.3f})", color="#ff7f0e")
    axes[2].set_xticks(x_pos)
    axes[2].set_xticklabels(["Drift", "Sine FM", "Chirp", "Comb"], rotation=15)
    axes[2].set_ylim(0, 1.12)
    axes[2].set_ylabel("Recall @ 5% FPR")
    axes[2].set_title("Blind Detection Across Signal Families")
    axes[2].legend(fontsize=8)

    plt.tight_layout()
    fig.savefig(fig_dir / "exp_001_voyager_blind_seti.png", dpi=150)
    plt.close(fig)

    out = {
        "voyager1_calibration": {
            "source_name": meta_cal["source_name"],
            "n_time": meta_cal["n_time"],
            "n_freq_slice": meta_cal["n_freq"],
            "top_hit": top_hit,
        },
        "blind_benchmark": {
            "n_train_bg": len(train_bg),
            "n_test_ctrl": len(test_ctrl),
            "n_test_injected": len(test_inj_base),
            "cortex_roc_auc": cortex_auc,
            "linear_roc_auc": linear_auc,
            "per_family": per_family,
        },
        "iq_sdr_verification": iq_res,
    }
    (results_dir / "exp_001_voyager_and_blind_seti.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def run_exp_002(results_dir: Path, fig_dir: Path, seed: int = 20261207) -> dict[str, Any]:
    print("[EXP-002] Running Agnostic Biosignatures & NASA Exoplanet Archive profiling...")
    data_dir = find_repo_root() / "data" / "processed"
    ps_table = pq.read_table(data_dir / "nasa_exoplanets.parquet").to_pylist()
    tr_table = pq.read_table(data_dir / "nasa_transitspec.parquet").to_pylist()

    k2_rows = [r for r in ps_table if r.get("pl_name") == "K2-18 b"]
    k2_18b = k2_rows[0] if k2_rows else {}

    worlds = generate_planetary_benchmark(seed=seed)
    obs_cmp = evaluate_three_observers(worlds)
    gs_res = run_gray_scott_morphogenesis(n=64, steps=400)

    # Plot EXP-002 figure
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    observers = ["earth_centric_observer", "anaerobe_alien_observer", "axiom_agnostic_observer"]
    labels = ["Earth-Centric\n(O2 + 288K)", "Anaerobe-Alien\n(Rejects O2!)", "AXIOM Agnostic\n(Gibbs Diseq)"]
    aucs = [obs_cmp[o]["roc_auc"] for o in observers]
    earth_rec = [obs_cmp[o]["modern_earth_oxic_recall"] for o in observers]
    alien_rec = [obs_cmp[o]["cryo_alien_recall"] for o in observers]

    xp = np.arange(len(observers))
    axes[0].bar(xp - 0.25, aucs, width=0.25, label="Overall ROC-AUC", color="#2ca02c")
    axes[0].bar(xp, earth_rec, width=0.25, label="Modern Earth Recall", color="#1f77b4")
    axes[0].bar(xp + 0.25, alien_rec, width=0.25, label="Cryo-Alien Recall", color="#9467bd")
    axes[0].set_xticks(xp)
    axes[0].set_xticklabels(labels)
    axes[0].set_ylim(0, 1.15)
    axes[0].set_ylabel("Score")
    axes[0].set_title("Observer Bias vs. Thermodynamic Agnostic Detection")
    axes[0].legend(fontsize=8)

    # Scatter of Specific Gibbs Disequilibrium vs Temperature
    for arch, col, lbl in [
        ("abiotic_equilibrium", "#7f7f7f", "Abiotic Equilibrium"),
        ("modern_earth_oxic", "#1f77b4", "Modern Earth-like (Oxic)"),
        ("archean_anoxic", "#ff7f0e", "Archean Anoxic"),
        ("cryo_alien", "#9467bd", "Cryo-Alien (NH3/CH4)"),
    ]:
        sub = [w for w in worlds if w["archetype"] == arch]
        axes[1].scatter(
            [w["temp_k"] for w in sub],
            [max(w["specific_gibbs_diseq"], 1e-6) for w in sub],
            c=col,
            alpha=0.75,
            s=24,
            label=lbl,
        )
    axes[1].set_yscale("log")
    axes[1].set_xlabel("Planetary Temperature (K)")
    axes[1].set_ylabel("Specific Gibbs Disequilibrium (Delta G / RT)")
    axes[1].set_title("Thermodynamic Biosignature Separation Across 160 Worlds")
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    fig.savefig(fig_dir / "exp_002_observer_bias_biosignatures.png", dpi=150)
    plt.close(fig)

    out = {
        "nasa_pscomppars_count": len(ps_table),
        "nasa_transitspec_count": len(tr_table),
        "k2_18_b_record": k2_18b,
        "observer_comparison": obs_cmp,
        "gray_scott_morphogenesis": gs_res,
    }
    (results_dir / "exp_002_agnostic_biosignatures.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def run_exp_003(results_dir: Path, fig_dir: Path) -> dict[str, Any]:
    print("[EXP-003] Analyzing real LIGO GW150914 H1 and L1 gravitational-wave strain...")
    raw_dir = find_repo_root() / "data" / "raw"
    h1_strain, fs_h1, t0_h1 = load_ligo_strain(raw_dir / "H-H1_GWOSC_4KHZ_R1-1126259447-32.hdf5")
    l1_strain, fs_l1, t0_l1 = load_ligo_strain(raw_dir / "L-L1_GWOSC_4KHZ_R1-1126259447-32.hdf5")

    h1_w = whiten_and_bandpass_gw(h1_strain, fs_h1)
    l1_w = whiten_and_bandpass_gw(l1_strain, fs_l1)

    # Event window around GW150914 merger (GPS 1126259462.42 -> ~15.42 s into 32 s file)
    t_rel = np.arange(len(h1_w)) / fs_h1
    win_mask = (t_rel >= 15.10) & (t_rel <= 15.60)
    h1_win = h1_w[win_mask]
    l1_win = l1_w[win_mask]
    t_win = t_rel[win_mask]

    # Cross-correlate H1 and (-L1) (LIGO arms are rotated ~90 deg, giving inverted antenna polarity)
    corr = signal.correlate(h1_win, -l1_win, mode="full") / (
        np.linalg.norm(h1_win) * np.linalg.norm(l1_win) + 1e-12
    )
    lags = signal.correlation_lags(len(h1_win), len(l1_win), mode="full")
    max_lag_samples = int(0.015 * fs_h1)
    valid = np.abs(lags) <= max_lag_samples
    best_idx = int(np.argmax(np.abs(corr[valid])))
    lag_samples = int(lags[valid][best_idx])
    lag_ms = float((lag_samples / fs_h1) * 1000.0)
    corr_peak = float(corr[valid][best_idx])
    h1_peak_snr = float(np.max(np.abs(h1_win)))
    l1_peak_snr = float(np.max(np.abs(l1_win)))

    # Plot EXP-003 figure
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    zoom = (t_win >= 15.35) & (t_win <= 15.46)
    axes[0].plot(t_win[zoom] - 15.0, h1_win[zoom], label="H1 (Hanford)", alpha=0.85)
    axes[0].plot(t_win[zoom] - 15.0, -l1_win[zoom], label="-L1 (Livingston, inverted)", alpha=0.80)
    axes[0].set_title("GW150914 Whitened Strain (35-350 Hz)")
    axes[0].set_xlabel("Time since 1126259462.0 GPS (s)")
    axes[0].set_ylabel("Whitened Amplitude (sigma)")
    axes[0].legend(fontsize=8)

    axes[1].plot((lags[valid] / fs_h1) * 1000.0, corr[valid], color="#d62728")
    axes[1].axvline(-10.01, color="k", linestyle="--", linewidth=1, label="Light-cone bound (+/-10.01 ms)")
    axes[1].axvline(10.01, color="k", linestyle="--", linewidth=1)
    axes[1].set_title(f"H1 / -L1 Cross-Correlation (lag={lag_ms:.2f} ms, r={corr_peak:.3f})")
    axes[1].set_xlabel("Time Lag (ms)")
    axes[1].set_ylabel("Normalized Correlation")
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    fig.savefig(fig_dir / "exp_003_ligo_gw150914.png", dpi=150)
    plt.close(fig)

    out = {
        "gps_start": t0_h1,
        "sample_rate_hz": fs_h1,
        "h1_peak_whitened_sigma": h1_peak_snr,
        "l1_peak_whitened_sigma": l1_peak_snr,
        "lag_ms": lag_ms,
        "h1_l1_cross_corr_peak": corr_peak,
        "ligo_chord_light_travel_ms": 10.01,
        "causal_light_cone_satisfied": abs(lag_ms) <= 10.05,
    }
    (results_dir / "exp_003_ligo_gw150914.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def run_exp_004(results_dir: Path, fig_dir: Path) -> dict[str, Any]:
    print("[EXP-004] Running AXIOM Nexus hidden-sector portal phase diagram & resonant bridge...")
    res = run_portal_phase_diagram_and_bridge()

    # Plot EXP-004 figure
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    eps_vals = sorted(set(r["epsilon"] for r in res["phase_grid"]))
    sig_vals = sorted(set(r["noise_std"] for r in res["phase_grid"]))
    te_mat = np.zeros((len(eps_vals), len(sig_vals)))
    for r in res["phase_grid"]:
        i = eps_vals.index(r["epsilon"])
        j = sig_vals.index(r["noise_std"])
        te_mat[i, j] = r["transfer_entropy_b_to_a_bits"]

    im = axes[0].imshow(te_mat, aspect="auto", origin="lower", cmap="plasma")
    axes[0].set_xticks(range(len(sig_vals)))
    axes[0].set_xticklabels([str(s) for s in sig_vals])
    axes[0].set_yticks(range(len(eps_vals)))
    axes[0].set_yticklabels([str(e) for e in eps_vals])
    axes[0].set_xlabel("Observer Noise sigma")
    axes[0].set_ylabel("Portal Coupling epsilon")
    axes[0].set_title(f"Transfer Entropy T(B->A) [bits] (AUC={res['overall_detection_roc_auc']:.3f})")
    fig.colorbar(im, ax=axes[0])

    freqs = [b["drive_freq_rad_s"] for b in res["bridge_sweep"]]
    e_b = [b["sector_b_energy_peak"] for b in res["bridge_sweep"]]
    axes[1].plot(freqs, e_b, "o-", color="#1f77b4", label="Sector B Peak Energy")
    axes[1].axvline(res["true_omega_b_rad_s"], color="#2ca02c", linestyle="--", label=f"True omega_B ({res['true_omega_b_rad_s']:.3f})")
    axes[1].axvline(res["blind_discovered_omega_rad_s"], color="#d62728", linestyle=":", label=f"Blind Agent Hat ({res['blind_discovered_omega_rad_s']:.3f})")
    axes[1].set_xlabel("Sector A Drive Frequency omega_drive (rad/s)")
    axes[1].set_ylabel("Excited Sector B Energy")
    axes[1].set_title(f"Resonant Normal-Mode Bridge ({res['bridge_amplification_ratio']:.1f}x Gain)")
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    fig.savefig(fig_dir / "exp_004_hidden_portal_nexus.png", dpi=150)
    plt.close(fig)

    (results_dir / "exp_004_hidden_portal_nexus.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


def run_exp_005(results_dir: Path, fig_dir: Path) -> dict[str, Any]:
    print("[EXP-005] Running AXIOM Quantum, Genesis, and Continuum audits...")
    ds = simulate_double_slit_complementarity()
    dp = simulate_dark_photon_portal()
    gjw = simulate_gjw_wormhole_channel()
    gen = verify_genesis_physics()
    cont = run_continuum_suite()

    # Plot EXP-005 figure
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.3))
    axes[0].plot([r["gamma_dephasing"] for r in ds], [r["visibility_V"] for r in ds], "o-", label="Visibility V")
    axes[0].plot([r["gamma_dephasing"] for r in ds], [r["distinguishability_D"] for r in ds], "s-", label="Distinguishability D")
    axes[0].plot([r["gamma_dephasing"] for r in ds], [r["V2_plus_D2"] for r in ds], "^--", label="V^2 + D^2")
    axes[0].set_title("Quantum Double-Slit Complementarity")
    axes[0].set_xlabel("Which-Path Dephasing gamma")
    axes[0].set_ylabel("Value")
    axes[0].legend(fontsize=8)

    axes[1].plot([r["g_coupling"] for r in gjw], [r["quantum_mutual_info_bits"] for r in gjw], "o-", color="#9467bd")
    axes[1].set_title("8-Qubit GJW Wormhole Channel I(R_ref : R_out)")
    axes[1].set_xlabel("Double-Trace Coupling g")
    axes[1].set_ylabel("Mutual Information (bits)")

    b_vals = [r["impact_parameter_rs"] for r in cont["schwarzschild_curve"]]
    def_num = [r["deflection_rad"] for r in cont["schwarzschild_curve"]]
    def_ana = [r["analytical_gr_deflection_rad"] for r in cont["schwarzschild_curve"]]
    axes[2].plot(b_vals, def_num, "o", label="Rust RK4 Geodesic")
    axes[2].plot(b_vals, def_ana, "-", label="Analytical Einstein GR")
    axes[2].set_title("Schwarzschild Null Deflection Validation")
    axes[2].set_xlabel("Impact Parameter b / r_s")
    axes[2].set_ylabel("Deflection Angle (rad)")
    axes[2].legend(fontsize=8)

    plt.tight_layout()
    fig.savefig(fig_dir / "exp_005_quantum_and_continuum.png", dpi=150)
    plt.close(fig)

    out = {
        "quantum_double_slit": ds,
        "quantum_dark_photon": {
            "epsilon": dp["epsilon"],
            "p_dark_at_wall": dp["p_dark_at_wall"],
            "max_p_regenerated": max(dp["p_regenerated"]),
            "max_relative_error_vs_analytic": dp["max_relative_error_vs_analytic"],
        },
        "quantum_gjw_channel": gjw,
        "genesis": gen,
        "continuum": cont,
    }
    (results_dir / "exp_005_quantum_and_continuum.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def main() -> None:
    root = find_repo_root()
    results_dir = root / "results"
    fig_dir = results_dir / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    print("[ATLAS] Fetching/verifying real scientific datasets...")
    atlas_summary = fetch_all_datasets()
    print("[ATLAS] Datasets ready:", json.dumps(atlas_summary, indent=2))

    run_exp_001(results_dir, fig_dir)
    run_exp_002(results_dir, fig_dir)
    run_exp_003(results_dir, fig_dir)
    run_exp_004(results_dir, fig_dir)
    run_exp_005(results_dir, fig_dir)
    print("[DONE] All 5 PROJECT AXIOM experiments completed successfully.")


if __name__ == "__main__":
    main()
