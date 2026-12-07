# PROJECT AXIOM — Phase III: EVENT HORIZON (`v0.3.0`)

**JackStar Observatory — Event Horizon (Powered by AXIOM)**  
*Autonomous Scientific Discovery, Real Anomaly Forensics, Auditory Lab & Computational Physics Framework*

> *Do not break the laws of reality. Discover the laws we have yet to understand.*

## Quickstart & Unified Launchers

```powershell
# 1. Start full local Observatory stack (AstroControl TCP :9000 + Observatory Web :8765)
.\START_OBSERVATORY.ps1
.\STATUS_OBSERVATORY.ps1
.\STOP_OBSERVATORY.ps1

# 2. Build & test the high-performance Rust engine
$env:CARGO_BUILD_JOBS = "4"
Push-Location rust ; cargo test --release ; cargo build --release ; Pop-Location

# 3. Run full research campaigns (Phase I..III: EXP-001..EXP-050) & Auditory Lab
.\RUN_RESEARCH_CAMPAIGN.ps1
.\EXPORT_RESEARCH_PACKAGE.ps1

# 4. Run full verification & invariant audit (Rust + Pytest + 26 Audit Checks)
uv run pytest -v
uv run axiom audit
```

## Operational PowerShell Scripts

- `START_OBSERVATORY.ps1` / `STOP_OBSERVATORY.ps1` / `RESTART_OBSERVATORY.ps1` / `STATUS_OBSERVATORY.ps1` — Clean, user-controlled local orchestration for `AstroControlSim` (50-antenna virtual TCP bridge on `127.0.0.1:9000`) and `AXIOM Observatory` (`http://127.0.0.1:8765`), with zero persistent OS startup services.
- `RUN_RESEARCH_CAMPAIGN.ps1` — Executes the Phase III real-data + physics simulation campaign (`EXP-025`–`EXP-050`) and generates the `AXIOM Auditory Lab` catalog.
- `EXPORT_RESEARCH_PACKAGE.ps1` — Rebuilds the organized Desktop library (`Desktop\AXIOM\`), Word `.docx` reports, `GUIA_DE_ESCUCHA.docx`, `AXIOM_MASTER_REVIEW.docx`, and `AXIOM_REVIEW_PACKAGE.zip`.
- `RESUME_RESEARCH.ps1` — Prints the latest verified status, audit health, and exact next-step resumption pointers.

## Phase III: EVENT HORIZON Highlights (`v0.3.0`)

- **P0 Critical Scientific Audit & Corrections (`EXP-025`, `EXP-026`, `EXP-050`):**
  - Fixed Phase II's `GW170814` arrival lags via PSD-weighted complex inspiral matched filtering ($M_c = 27.0\,M_\odot$), achieving **exact `0.0000 ms` triangle closure** (`H1-L1 = +6.43 ms`, `V1-H1 = +7.29 ms`, `V1-L1 = +13.72 ms`, consistent with Abbott et al. PRL 2017).
  - Audited the 79 GBT `OFF-1` (`0012`) narrowband spikes across the full **6-scan ABACAD cadence** (`0011`..`0016`, `~29.2 min`, `5.66M` fine channels), refuting Phase II's premature continuous birdie classification: `0` spikes occurred in the first 200 s and `77.2%` peaked in a single ~65 s transient burst near `t = 12–13` (`0/79` recurring in the other 5 scans).
  - Replaced uncalibrated `0.00 FA/hr` claims with paired bootstrap significance testing (`AXIOM Cortex AUC = 0.947` vs `Linear Dedrift 0.713`, `ΔAUC = +0.233`, `p = 0.001`) and exact Poisson 95% upper bounds, honestly exposing cross-pointing background shift (`80/80` FPs when applying an `OFF-2` threshold directly to `OFF-3`).
- **Real Deep-Sky Mining & Historical Anomalies Lab (`EXP-028`, `EXP-031`):**
  - Analyzed real NASA MAST Kepler Q16 FITS photometry of **Tabby's Star (`KIC 8462852`)**, blindly measuring the historic **`20.72%` dip** (`47.67σ` at `BKJD 1519.52`), plus real GWOSC `GW170817` (`H1 SNR = 11.44`, `L1 SNR = 14.01`) and `GW190521`, alongside explicitly labeled reconstructions of `Wow!`, `BLC1`, and `FRB 121102` vs `Peryton`.
  - Executed 0–48 h lagged real NOAA SWPC cross-observatory space-weather correlation (best lag `48 h`: `r = 0.310`, `p_bonferroni = 1.000` — honest null) and live RTSW solar wind (`490.6 km/s` mean) & IMF `Bz` (`-9.55` to `+10.64 nT`).
- **Unknown Signal Intelligence, NEXUS-SSH & Photochemical ODE Biosignatures (`EXP-029..045`):**
  - Multi-domain blind detector (Hilbert, Cepstrum, LZ76, zlib, DWT, Recurrence OOD), Fisher observability bounds (`AXIOM Beyond`), and a 7-role `InternalScientificCommittee` feeding `registry/phenomena_registry.json`.
  - Upgraded `NEXUS-SSH` to Resonant QPSK + Full-Duplex local echo cancellation + Hamming(7,4) FEC + CRC-8 across 5 seeds: **`0.00%` BER**, **`100%` CRC pass**, and **`0.2286 bits/sim-s`** coupled vs **`46.88%` post-FEC BER** and **`0.0%` CRC** at adversarial null `eps = 0`.
  - Validated biosignature discrimination on `n = 150` independent forward photochemical ODE worlds (`ROC-AUC = 1.000` vs Naive Gibbs `0.526` and 4 biased observers).
- **AXIOM Auditory Lab & Observatory v3:**
  - Generated **13 scientifically derived signals / 130 audio files** (lossless `.wav` + `.mp3` across 5 processing variants: direct, 0.5x slowed, 2x sped, bandpass filtered, spectral-denoised) organized in 11 epistemic folders under `Desktop\AXIOM\11_BIBLIOTECA_SONORA\`, with real spectrograms, `ficha.md`/`ficha.json`, `GUIA_DE_ESCUCHA.docx`, `AXIOM_TOP_SIGNALS.m3u`, and an interactive WebAudio scientific player inside `AXIOM Observatory`.

## Phase II Highlights (`v0.2.0`)

- **Real Radio Astronomy ABAC Campaign (`EXP-010`, `018`, `019`, `020`):** Scanned `3,774,880` fine GBT channels across 4 real scans (`ON1`, `OFF1`, `ON2`, `OFF2`, `202.55 MB`). Blindly confirmed `Voyager 1` (`AX-RF-000001`, `1010`, `SNR 558.3`, `-237.49 Hz` ON1→ON2 shift) and reported **0 unresolved extraterrestrial candidates**.
- **Honest Phase I Audit (`EXP-013`, `022`, `024`):** Replaced saturated `ROC-AUC = 1.000` benchmarks with strict cross-scan low-SNR injection-recovery curves and 60 hard abiotic photolysis/volcanic false-positive worlds.
- **Ecosystem Integration & 5 Real Bug Fixes:** Audited adapters for `omnisky-miner` (`30b7eda5`) and `AstroControlSim` (`994787d4`), eliminating random dummy CNN weights, fallback coordinates, fake IPFS CIDs, synthetic sine-wave audio, and partial TCP 86-byte framing.
