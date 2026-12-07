# Hypothesis Evaluation Report (`HYPOTHESIS_EVALUATION.md`)

| Hypothesis ID | Domain | Origin | Outcome | Key Quantitative Evidence |
|---|---|---|---|---|
| **H-P2-1** | Cross-Scan Blind Radio SETI (`EXP-022`/`024`) | `REAL_OBS_WITH_SYNTHETIC_INJECTION` | **Supported (Realistic Threshold)** | Cross-scan `OFF1->ON2` AUC `0.714` (unsup) / `0.800` (calibrated) vs `0.647` (linear); `0.951–0.978` at `14 sigma`; `0.00` FA/hr. |
| **H-P2-2** | Full 2.93 MHz GBT ABAC Sky Anomalies (`EXP-010`/`018`) | `REAL_OBSERVATION` | **Null Outside Voyager 1** | Voyager 1 (`1010`, `SNR 558.3`, `-237.49 Hz` shift) confirmed; 48 `OFF-1` spikes rejected as `INSTRUMENTAL_ARTIFACT`; `0` unresolved sky anomalies. |
| **H-P2-3** | Hard Abiotic False-Positive Resilience (`EXP-013`) | `PHYSICAL_SIMULATION` | **Naive Refuted / Context Supported** | Naive Gibbs collapsed to `AUC = 0.556` (`100%` hard abiotic FPR); photochemical context achieved `AUC = 0.9986` (`0%` hard FPR). |
| **H-P2-4** | Blind Symbolic Regression Law Discovery (`EXP-006`) | `PHYSICAL_SIMULATION` | **Supported (Model Result)** | SINDy recovered exact nonlinear coupled ODE (`err = 0.0081`, held-out $R^2 = 0.999988$, `0` spurious terms) and `0.0` at $\varepsilon = 0$. |
| **H-P2-5** | Bidirectional Coupled-Sector Digital Channel (`EXP-007`) | `PHYSICAL_SIMULATION` | **Supported (Model Result)** | Effective capacity `0.190 bits/sim-s` (`BER = 0.125`) at low noise; collapses at $\varepsilon = 0$ (`BER = 0.625`, causal null passed). |
| **H-P2-6** | Real 3-Detector `GW170814` Causality (`EXP-009`) | `REAL_OBSERVATION` | **Verified** | All 3 baselines causal (`H1-L1 = 8.06 ms`, `H1-V1 = 23.93 ms`, `L1-V1 = -21.24 ms`). |
| **H-P2-7** | Instantaneous Solar X-Ray vs Geomagnetic `Kp` (`EXP-023`) | `REAL_OBSERVATION` | **Refuted (Zero-Lag Null)** | `r = 0.0371`, circular-shift permutation `p = 0.896` across 56 real 3h NOAA buckets. |
| **H-P2-8** | Adversarial Causality & No-Signaling Violations (`EXP-016`) | `PHYSICAL_SIMULATION` | **Refuted (All 4 Attacks Blocked)** | CFL violation, quantum $g=0$ no-signaling, tachyonic bound, and Morris-Thorne NEC all strictly enforced/flagged. |
