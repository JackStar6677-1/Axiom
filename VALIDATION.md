# PROJECT AXIOM — Mathematical & Physical Validation Ledger (`VALIDATION.md`)

All checks below are programmatically enforced by `uv run axiom audit`, `cargo test --release`, and `uv run pytest -v`.

| Invariant / Check | Domain | Required Threshold | Measured Value | Status |
|---|---|---|---|---|
| Voyager 1 GBT blind carrier recovery | Radio Astronomy | `SNR > 20.0` | `584.40` (`8419.5427 MHz`, `-0.375 Hz/s`) | **PASS** |
| Blind SETI anomaly ensemble (`AXIOM Cortex`) | Machine Learning | `ROC-AUC > 0.90` | `1.0000` (40 ctrl / 40 inj) | **PASS** |
| Agnostic thermodynamic biosignature (`AXIOM Bios`) | Astrobiology | `ROC-AUC > 0.95` | `1.0000` (160 worlds, `0.0%` FPR) | **PASS** |
| Gibbs elemental conservation error | Thermodynamics | `< 1e-7` | `< 1e-7` (`pytest` verified) | **PASS** |
| LIGO GW150914 H1/-L1 propagation lag | Relativity / GW | `<= 10.05 ms` | `7.324 ms` (`r = 0.4705`) | **PASS** |
| Klein-Gordon symplectic energy drift | Field Theory | `< 1e-6` | `< 1e-6` | **PASS** |
| Klein-Gordon causal light-cone leakage | Causality | `< 1e-8` | `< 1e-8` | **PASS** |
| Two-sector portal joint energy drift | Coupled Fields | `< 1e-4` | `2.874e-5` | **PASS** |
| Lindblad density-matrix trace & positivity | Quantum Mechanics | `|Tr-1| < 1e-12`, `eig >= -1e-12` | `2.22e-16`, `>= 0.0` | **PASS** |
| Double-slit complementarity bound | Quantum Mechanics | `V^2 + D^2 <= 1 + 1e-9` | `<= 1.000000` | **PASS** |
| 8-qubit GJW causality at `g = 0` | Quantum Info | `I(R_ref : R_out) < 1e-12` | `< 1e-12` | **PASS** |
| Schwarzschild GR null deflection error | General Relativity | `< 1.5%` | `0.304%` (`null_drift <= 2.20e-9`) | **PASS** |
| Morris-Thorne wormhole NEC audit | General Relativity | `nec_violated == True` | `True` (`nec_min = -0.07958`) | **PASS** |
