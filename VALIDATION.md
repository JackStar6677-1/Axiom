# PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)

> **Software Tests vs. Scientific Claims:** Passing `cargo test` and `pytest` validates numerical accuracy, conservation laws, protocol framing, and software regression fixes — it does NOT constitute empirical proof of extraterrestrial life or hidden physical sectors.

## Phase I + Phase II Programmatic Audit (`uv run axiom audit` — 19/19 Checks)

| Invariant / Check | Evidence Origin | Required Threshold | Measured Value | Status |
|---|---|---|---|---|
| Voyager 1 GBT ABAC `1010` carrier recovery | `REAL_OBSERVATION` | `SNR > 20`, shift matches drift | `SNR = 558.3` (`8419.542731 MHz`, shift `-237.49 Hz`) | **PASS** |
| Full 2.93 MHz GBT ABAC 4-scan coverage | `REAL_OBSERVATION` | `>= 3.5M` fine channels | `3,774,880` channels (`57.57M` trials/scan) | **PASS** |
| Cross-scan held-out SETI (`OFF1→OFF2→ON2`) | `REAL_OBS_WITH_SYNTHETIC_INJECTION` | Calibrated `AUC > 0.75`, honest CI | Unsup `0.714 [0.643, 0.798]`; Cal `0.800 [0.734, 0.864]`; `0.00 FA/hr` | **PASS** |
| Hard abiotic biosignature stress audit (`EXP-013`) | `PHYSICAL_SIMULATION` | Context `AUC > 0.95` vs naive failure | Naive `0.556` (`100%` hard FPR) → Context `0.9986` (`0.0%` hard FPR) | **PASS** |
| LIGO `GW150914` causal lag | `REAL_OBSERVATION` | `<= 10.05 ms` | `7.324 ms` (`r = 0.4705`) | **PASS** |
| LIGO/Virgo `GW170814` 3-detector causality | `REAL_OBSERVATION` | All 3 chords causal | `H1-L1 = 8.06 ms`, `H1-V1 = 23.93 ms`, `L1-V1 = -21.24 ms` | **PASS** |
| NOAA SWPC `GOES-18` vs `Kp` permutation null | `REAL_OBSERVATION` | Circular-shift permutation test | `r = 0.0371`, `p = 0.896` (Honest Negative Result) | **PASS** |
| Blind SINDy equation discovery (`EXP-006`) | `PHYSICAL_SIMULATION` | Held-out $R^2 > 0.995$, null `0.0` | $R^2 = 0.999988$, err `0.0081`, null `0.0000` (`0` spurious) | **PASS** |
| Bidirectional portal channel (`EXP-007`) | `PHYSICAL_SIMULATION` | `eps=0` null capacity collapse | `0.190 bits/sim-s` (`BER 0.125`) vs `eps=0` (`BER 0.625`) | **PASS** |
| Evolutionary discovery + tachyonic rejection (`EXP-008`) | `PHYSICAL_SIMULATION` | Null `E_B < 1e-12`, reject unstable | `3` tachyonic configs rejected; `eps=0` `E_B = 0.0` | **PASS** |
| Adversarial causality & no-signaling (`EXP-016`) | `PHYSICAL_SIMULATION` | 4/4 attacks blocked/flagged | CFL, Quantum `g=0`, Tachyonic bound, Morris-Thorne NEC (`4/4`) | **PASS** |
| Schwarzschild GR null deflection (`EXP-005`) | `PHYSICAL_SIMULATION` | Error `< 1.5%` | `0.304%` (`null_drift <= 2.20e-9`) | **PASS** |
| Companion repo regression fixes (`pytest`) | `TEST_DATA` | 5/5 integrity bugs eliminated | Dummy CNN, dummy coords, mock CID, fake WAV, partial TCP — all verified | **PASS** |


## Phase III (EVENT HORIZON) Additional Programmatic Audit Checks (26/26 Total)

| Invariant / Check | Evidence Origin | Required Threshold | Measured Value | Status |
|---|---|---|---|---|
| `EXP-025` GW170814 matched-filter closure | `REAL_OBSERVATION` | Closure `= 0.000 ms`, PRL 2017 match | `H1-L1 = +6.43 ms`, `V1-H1 = +7.29 ms`, `V1-L1 = +13.72 ms`, res `0.000 ms` | **PASS** |
| `EXP-026` GBT OFF-1 79-spike forensic audit | `REAL_OBSERVATION` | Time-bin & spacing forensics | `0` in `t=0..10`; `77.2%` peak in `t=12-13` (transient burst, refutes static birdie) | **PASS** |
| `EXP-028` Real Kepler Q16 Tabby's Star dip | `REAL_OBSERVATION` | Dip `> 15%` from real FITS | `20.72%` dip (`47.67 sigma`, 3,161 cadences) | **PASS** |
| `EXP-035/036` NEXUS-SSH (5 seeds + null) | `PHYSICAL_SIMULATION` | `100%` CRC coupled, `0%` CRC at `eps=0` | Post-FEC BER `0.00%`, goodput `0.229 b/s`, rev BER `0.00%`, `eps=0` CRC `0%` | **PASS** |
| `EXP-044` Independent ODE Biosignatures | `PHYSICAL_SIMULATION` | Zero-shot OOD audit (`n=150`) | Phase II formula `1.000` vs Naive Gibbs `0.526` | **PASS** |
| `EXP-049` Live 3-Project TCP Integration | `SIMULATED_INSTRUMENT` | 86-byte async TCP 50 antennas | `50/50` antennas slewed & read live | **PASS** |
| `EXP-050` Reserved ON-3/OFF-3 Paired Audit | `REAL_OBS_WITH_SYNTHETIC_INJECTION` | Paired bootstrap + Poisson upper bound | Unsup `0.947` vs Linear `0.713` (`p = 0.001`); OFF-3 shift exposed | **PASS** |
