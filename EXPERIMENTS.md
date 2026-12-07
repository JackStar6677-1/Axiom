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
