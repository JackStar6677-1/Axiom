# PROJECT AXIOM — Experimental Log & Measured Results (`EXPERIMENTS.md`)

All five experiments were executed end-to-end via `uv run python scripts/run_all_experiments.py` (`seed = 20261207`).

## EXP-001 — Real GBT Voyager 1 Recovery & Blind SETI Benchmark (`results/exp_001_voyager_and_blind_seti.json`)

- **Stage 1 (Real GBT Calibration):** On `voyager1_gbt_2020.h5` (`8419.45–8419.62 MHz`, `60,847` channels $\times$ `16` integrations), Rust `dedrift_search` blindly recovered `VOYAGER-1` at **`8419.54273 MHz`**, Doppler drift **`-0.375 Hz/s`**, **`SNR = 584.40`**, Spectral Kurtosis **`5.167`**, channel entropy **`0.655`**.
- **Stage 2 (Blind Injection Benchmark on Real Off-Signal GBT Noise):** `AgnosticAnomalyEnsemble` was trained *exclusively* on 80 uninjected background windows (`256` channels each) and evaluated on 40 pure-noise controls + 40 blind injections (`SNR 4.5–11.0`, 10 per family):
  - **AXIOM Cortex ROC-AUC:** **`1.0000`** (`100%` recall @ 5% FPR on `drifting_narrowband`, `sinusoidal_fm`, `chirped_burst`, and unseen `hidden_portal_comb`).
  - **Classical Linear Dedrift ROC-AUC:** **`0.99375`** (`80%` recall @ 5% FPR on `chirped_burst`).
- **Baseband I/Q SDR Verification:** `512/512` bits recovered (`BER = 0.0`, `EVM_RMS = 0.0124`).
- **Figure:** `results/figures/exp_001_voyager_blind_seti.png`

## EXP-002 — Observer-Bias vs. Agnostic Thermodynamic Biosignatures (`results/exp_002_agnostic_biosignatures.json`)

- **NASA Exoplanet Archive:** Ingested `501` `pscomppars` worlds (including `K2-18 b`: $R = 2.37\,R_\oplus$, $M = 8.92\,M_\oplus$, $T_{\text{eq}} = 284\text{ K}$, $S = 1.005\,S_\oplus$) and `400` `transitspec` rows.
- **160-World Observer Comparison:**

| Observer | ROC-AUC | Accuracy | FPR | Modern Earth Recall | Archean Anoxic Recall | Cryo-Alien Recall |
|---|---|---|---|---|---|---|
| `EarthCentricObserver` | `0.9531` | `0.6875` | `0.000` | `1.00` | `0.00` | `0.00` |
| `AnaerobeAlienObserver` | `0.2620` | `0.4625` | `0.3875` | **`0.00`** | `0.00` | `1.00` |
| **`AxiomAgnosticObserver`** | **`1.0000`** | **`1.0000`** | **`0.000`** | **`1.00`** | **`1.00`** | **`1.00`** |

- **Gray-Scott Morphogenesis:** Spatial entropy reached **`1.150 bits`** (`std = 0.0876`) vs pure diffusion **`0.122 bits`** (`std = 0.0075`).
- **Figure:** `results/figures/exp_002_observer_bias_biosignatures.png`

## EXP-003 — LIGO GW150914 Multi-Detector Coherent Propagation (`results/exp_003_ligo_gw150914.json`)

- **Real GWOSC Data (`4096 Hz`):** Whitened and bandpassed (`35–350 Hz` + 60/120/180 Hz notches) `H1` and `L1` strains around GPS `1126259462.42`.
- **Measured Coincidence:** `H1 / -L1` cross-correlation peak **`r = 0.4705`** at time lag **`7.324 ms`**, strictly within the LIGO Hanford–Livingston chord speed-of-light bound (`±10.01 ms`).
- **Figure:** `results/figures/exp_003_ligo_gw150914.png`

## EXP-004 — Coupled Hidden-Sector Portal & Resonant Bridge (`results/exp_004_hidden_portal_nexus.json`)

- **30-Point Phase Diagram ($\varepsilon \times \sigma$):** Maximum joint Hamiltonian energy drift **`2.874e-5`**; blind portal detection **`ROC-AUC = 1.000`**.
- **Active Resonant Normal-Mode Bridge:** Sector A driving at candidate frequencies with Sector B initialized at zero amplitude achieved **`6.738x`** peak-to-off-resonant energy amplification (`omega_B_true = 2.109 rad/s`, `omega_discovered = 2.454 rad/s`).
- **Figure:** `results/figures/exp_004_hidden_portal_nexus.png`

## EXP-005 — Quantum Channels, Klein-Gordon Lattice & Continuum Audits (`results/exp_005_quantum_and_continuum.json`)

- **Double-Slit Lindblad Complementarity:** $V^2 + D^2 = 1.000000$ at $\gamma=0$, strictly $\le 1.0$ across all $\gamma \in [0, 8]$, trace error `2.22e-16`, `min_eigenvalue >= 0.0`.
- **Dark-Photon Kinetic Mixing:** Max relative error vs analytical oscillation formula **`< 1e-4`**.
- **8-Qubit GJW Wormhole Channel:** $I(R_{\text{ref}} : R_{\text{out}}) = 0.0$ (machine zero `< 1e-12`) at $g = 0$, and strictly positive for $g = \pm 1.2$.
- **AXIOM Genesis (Klein-Gordon):** `CFL = 0.20`, max energy drift **`< 1e-6`**, light-cone leakage **`< 1e-8`**.
- **AXIOM Continuum:** Schwarzschild weak-field deflection max relative error **`0.304%`** (`null_drift <= 2.20e-9`); Morris-Thorne wormhole `max_local_tetrad_speed = 1.0`, `nec_min_value = -0.07958 < 0`, **`nec_violated = True`**.
- **Figure:** `results/figures/exp_005_quantum_and_continuum.png`


## Phase II Campaign Summary (`EXP-006` through `EXP-024`)

Full structured outputs reside in `results/phase2_campaign_summary.json`, candidate Evidence Contract bundles in `evidence/AX-RF-000001..000009/` and `evidence/AX-GW-170814/`, Markdown discovery reports in `reports/*.md`, and publication-grade Word documents in `reports/word/*.docx`.

- **`EXP-006` (Blind SINDy):** Recovered `d2(x_a)/dt2 = (-1.4434)*x_a + (-0.4281)*x_b + (-0.3468)*x_a^3` (`heldout R^2 = 0.999988`, `0` spurious terms; `eps=0` null recovered `0.0000`).
- **`EXP-007` (Bidirectional Portal Channel):** `0.190 bits/sim-s`, `BER = 0.125`, energy/bit `0.0198` at low noise; collapses at `eps=0` (`BER = 0.625`).
- **`EXP-008` (Evolutionary Discovery):** 29 valid configs evaluated, `3` tachyonic configs rejected and archived; `eps=0` check `E_B = 0.0`.
- **`EXP-009` / `EXP-017` (`GW170814` 3-Detector):** `H1-L1 = 8.06 ms` (`r = -0.301`), `H1-V1 = 23.93 ms`, `L1-V1 = -21.24 ms` (all 3 chords strictly causal).
- **`EXP-010` / `018` / `019` / `020` (Real GBT ABAC 4-Scan):** `3,774,880` channels scanned; `AX-RF-000001` Voyager 1 confirmed (`1010`, `SNR = 558.3`, ON1→ON2 shift `-237.49 Hz`); 48 intermittent `OFF-1` zero-drift spikes classified as `INSTRUMENTAL_ARTIFACT`; `0` unresolved sky anomalies; `.0002` wavelet transient scan null (`ON1 0.674 < OFF1 1.787`).
- **`EXP-011` / `012` / `014` / `015` / `016`:** 1D→2D boundary info transfer (`0.112 bits`), Brusselator autocatalytic limit cycle (`std = 0.933` vs `0.0007`), EM/acoustic/scalar comparison, Misner-Sharp backreaction (`2m/r = 0.159`, WEC satisfied), and `4/4` adversarial causality attacks blocked/flagged.
- **`EXP-013` (Hard Abiotic Biosignatures):** Naive Gibbs collapsed to `ROC-AUC = 0.556` (`100%` hard-abiotic FPR on 60 UV photolysis / volcanic worlds); photochemical `CO/(CO+CH4)` context restored `ROC-AUC = 0.9986` (`0.0%` hard FPR).
- **`EXP-021` (AstroControlSim 50-Antenna UV):** `1,225` baselines, `53.1 arcsec` resolution @ 8.42 GHz, sidelobe `0.274` (`SIMULATED_INSTRUMENT`).
- **`EXP-022` / `024` (Cross-Scan Held-Out Low-SNR Sensitivity):** Train `OFF-1`, val `OFF-2`, test `ON-2` (`2.4–14.0 sigma` integrated): Linear `0.647 [0.570, 0.715]`, Unsup Cortex `0.714 [0.643, 0.798]` (`0.00 FA/hr`), Calibrated Triage `0.800 [0.734, 0.864]` (`Brier = 0.1786`), climbing to `0.951–0.978` at `14 sigma`.
- **`EXP-023` (NOAA SWPC Solar Radio & Space Weather):** `123` real `F10.7` obs (`mean 109.64 sfu`), `GOES-18 X-ray vs Kp` zero-lag `r = 0.0371`, circular-shift `p = 0.896` (honest negative result).
