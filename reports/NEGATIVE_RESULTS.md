# Negative Results, Refutations & Discarded Configurations (`NEGATIVE_RESULTS.md`)

In PROJECT AXIOM, refuting a hypothesis, identifying a false-positive regime, or discarding an unstable configuration is treated as a first-class scientific output.

## 1. Empirical Negative Results on Real Data

1. **Zero Unresolved Sky-Localized Radio Anomalies in GBT ABAC Band (`EXP-010`):**
   - Across `3,774,880` fine frequency channels (`57.57M` trials per scan) over 4 real GBT scans (`ON1`, `OFF1`, `ON2`, `OFF2`), **0 unresolved extraterrestrial or novel astrophysical candidates** survived ABAC filtering outside Voyager 1's known telemetry (`AX-RF-000001`).
   - All 8 top non-Voyager narrowband hits (`AX-RF-000002`..`000009`, part of 48 spikes in `OFF-1`) had exact `0.000 Hz/s` drift and `ABAC = 0100`, confirming instrumental birdie / RFI origin.
2. **Zero Broadband Transient Anomalies in High-Time-Resolution GBT `.0002` Scans (`EXP-019`):**
   - Multi-scale Daubechies-4 (`db4`) wavelet peak in `ON-1` (`0.674`) was lower than `OFF-1` (`1.787`), yielding no sky-localized transient bursts.
3. **No Instantaneous Zero-Lag Correlation Between Quiet-Sun GOES-18 X-Rays and Geomagnetic `Kp` (`EXP-023`):**
   - Across 56 aligned 3-hour real NOAA SWPC buckets, Pearson `r = 0.0371` with autocorrelation-preserving circular-shift permutation `p = 0.896` — statistically indistinguishable from null.
4. **Unreachable Remote Astronomical TAP Catalogs Recorded Honestly:**
   - `SIMBAD TAP` (SSL local issuer certificate error), `Gaia DR3 TAP` (HTTP 503), and `VizieR CHIME/FRB` (network timeout) failed live probes at `2026-12-07T14:23Z` and were logged in `data/manifest.json` under `unreachable_sources` without substituting synthetic catalog entries.

## 2. Methodological & Simulation Negative Results

1. **Phase I `ROC-AUC = 1.000` Over-Optimism Refuted (`EXP-013`, `EXP-022`, `EXP-024`):**
   - **Biosignatures (`EXP-013`):** Pure Gibbs thermodynamic disequilibrium fails catastrophically (`ROC-AUC = 0.556`, `100%` FPR) when abiotic M-dwarf UV $\text{CO}_2$ photolysis and volcanic outgassing are included without photochemical context.
   - **Radio SETI (`EXP-022`/`024`):** Below ~`6 sigma` integrated SNR on independent held-out `ON-2` scans, unsupervised detection drops toward chance (`AUC = 0.58–0.70`), rising cleanly to `0.951–0.978` only near `14 sigma`.
2. **Tachyonic Portal Couplings Discarded by `AXIOM Discovery` (`EXP-008`):**
   - `3` evolutionary configurations (`epsilon = 1.7597, 1.8452, 1.9623`) breached the stability bound $\varepsilon^2 < 0.85 m_A^2 m_B^2$ and were automatically rejected and archived.
3. **Zero-Coupling & No-Signaling Nulls Confirmed (`EXP-006`, `EXP-007`, `EXP-016`):**
   - SINDy recovered `0.0000` coupling at $\varepsilon=0$; bidirectional channel collapsed to noise (`BER = 0.625`) at $\varepsilon=0$; 8-qubit GJW wormhole mutual information remained `< 1e-12` at $g=0$; Morris-Thorne wormhole required exotic NEC violation (`nec_min = -0.0796`).
4. **External Repository Provenance Defect (`omnisky-miner`):**
   - `TEMP_CACHE/vlass_sample_4565.fits` is misnamed: FITS headers prove it is a `1990-12-22` optical UK Schmidt (DSS) plate, not a VLASS radio observation.
