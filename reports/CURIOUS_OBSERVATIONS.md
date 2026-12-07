# Curious Observations & Non-Trivial Findings (`CURIOUS_OBSERVATIONS.md`)

1. **Intermittent Stationary Comb in Real GBT Scan `OFF-1` (`0012`) vs Clean `OFF-2` (`0014`):**
   - Across identical processing thresholds (`SNR >= 10`), `OFF-1` (`0012`) exhibited **48 stationary zero-drift spikes (`drift = 0.000 Hz/s`)** distributed across `8418.66–8420.95 MHz` (`AX-RF-000002` through `AX-RF-000009`), whereas `OFF-2` (`0014`, 10 minutes later) exhibited **0**.
   - **Scientific Significance:** Demonstrates why single-scan SETI pipelines suffer massive false-alarm bursts from transient receiver/local-oscillator or local terrestrial interference, and validates ABAC multi-scan spatial filtering (`EXP-018`).
2. **Exact Multi-Scan Inter-Epoch Earth-Rotation Doppler Shift of Voyager 1 (`AX-RF-000001`):**
   - Between `ON-1` (`0011`) and `ON-2` (`0013`, separated by `636 s`), Voyager 1's carrier shifted by **`-237.49 Hz`**, implying an inter-scan mean drift rate of **`-0.3734 Hz/s`** that independently cross-validates the intra-scan de-drift estimate (`-0.350` to `-0.375 Hz/s`).
3. **Collapse of Naive Gibbs Disequilibrium Under Hard Abiotic Photolysis & Volcanism (`EXP-013`):**
   - While Phase I showed `ROC-AUC = 1.000` against pure equilibrium atmospheres, adding 60 realistic abiotic disequilibrium planets (M-dwarf UV $\text{CO}_2$ photolysis and volcanic $\text{CO}+\text{CH}_4+\text{H}_2$ outgassing) drove naive Gibbs disequilibrium to **`ROC-AUC = 0.556`** with **`100%` false-positive rate** on hard abiotic worlds.
   - Incorporating the photochemical ratio $\text{CO}/(\text{CO}+\text{CH}_4)$ and UV context restored **`ROC-AUC = 0.9986`** (`0.0%` hard abiotic FPR), empirically reinforcing the astrobiological rule that thermodynamic disequilibrium alone is necessary but NOT sufficient without photochemical context.
4. **Provenance Mismatch Caught in `omnisky-miner` Sample Cache:**
   - The file `external/omnisky-miner/TEMP_CACHE/vlass_sample_4565.fits` is named as a VLASS 3 GHz radio image, yet direct FITS header inspection revealed `TELESCOP = 'UK Schmidt - Doubl'` and `DATE-OBS = '1990-12-22T13:49:00'` — an archival optical Digitized Sky Survey (DSS) plate! Catching this prevents cross-band misinterpretation in future automated mining.
