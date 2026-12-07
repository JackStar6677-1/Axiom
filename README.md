<div align="center">

![PROJECT AXIOM — EVENT HORIZON Banner](docs/assets/axiom-banner.svg)

<br/>

[![Version](https://img.shields.io/badge/Version-v0.3.0%20EVENT%20HORIZON-0ea5e9?style=for-the-badge)](PROGRESS.md)
[![Rust Engine](https://img.shields.io/badge/Rust-axiom__core%20(7%2F7%20Tests)-ea580c?style=for-the-badge&logo=rust&logoColor=white)](rust/Cargo.toml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B%20(26%2F26%20Pytest)-3776ab?style=for-the-badge&logo=python&logoColor=white)](pyproject.toml)
[![Scientific Audit](https://img.shields.io/badge/Invariants-26%2F26%20Verified-10b981?style=for-the-badge)](VALIDATION.md)
[![Real Data](https://img.shields.io/badge/Public%20Data-324.26%20MB%20(29%20SHA--256)-6366f1?style=for-the-badge)](data/manifest.json)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](LICENSE)

<h3>
  <em>Autonomous Scientific Discovery, Real Anomaly Forensics, Auditory Lab &amp; Computational Physics Framework</em>
</h3>

<p>
  <a href="#-scientific-telemetry--benchmarks">Benchmarks</a> •
  <a href="#-top-verified-findings">Key Findings</a> •
  <a href="#-visual-evidence-real-experimental-plots">Visual Evidence</a> •
  <a href="#-honest-negative--refuted-results">Negative Results</a> •
  <a href="#-system-architecture">Architecture</a> •
  <a href="#-axiom-auditory-lab--live-observatory">Auditory Lab</a> •
  <a href="#-quickstart--reproducibility">Quickstart</a> •
  <a href="#-epistemic-governance">Epistemic Rules</a>
</p>

</div>

---

## Overview

**PROJECT AXIOM** (*JackStar Observatory — Event Horizon*) is a hybrid **Rust + Python** scientific research platform designed to investigate real astronomical, gravitational-wave, photometric, and space-weather archives alongside strictly separated computational physics simulations.

Built under an uncompromising anti-hardcoding and epistemic discipline:

> **Core Scientific Premise:** *Do not break the laws of reality. Discover the laws we have yet to understand.*  
> **Methodological Rule:** *Real data as foundation. Mathematics as language. Simulation as laboratory. Artificial intelligence as discovery tool. Reproducible evidence as criterion of truth.*

- **Zero fabricated detections:** AXIOM reports **0 confirmed extraterrestrial technosignatures** across `5.66M` real Green Bank Telescope channels, keeps `08_Origen_Desconocido/` strictly empty of synthetic sounds, and logs unreachable external APIs honestly without substituting fake records.
- **Self-correcting science:** Phase III audited and overturned premature Phase II conclusions — fixing `GW170814` arrival-lag closure (`-7.08 ms` → `0.0000 ms`), refuting a continuous birdie label on `OFF-1` via bin-by-bin burst forensics, and exposing real cross-pointing background shift (`80/80` FPs) to reject uncalibrated `"0.00 FA/hr"` claims.

---

## 📊 Scientific Telemetry & Benchmarks

![PROJECT AXIOM Verified Scientific Metrics Dashboard](docs/assets/axiom-metrics.svg)

| Dimension | Measured Value | Provenance / Verification |
| --- | --- | --- |
| **Real Public Data Ingested** | **`324.26 MB`** (`29` SHA-256 datasets) | [data/manifest.json](data/manifest.json) (`4` unreachable APIs logged honestly) |
| **Radio Astronomy Exposure** | **`5,662,320` fine GBT X-band channels** | `6-scan ABACAD` (`0011`–`0016`, `29.2 min`) + `2` high-time-res `.0002` scans |
| **Space Optical Photometry** | **`2,060.18 hours`** (`85.84 days`, `3,161` cadences) | Real NASA MAST Kepler Q16 FITS (`KIC 8462852` / Tabby's Star) |
| **Gravitational-Wave Events** | **`4` real GWOSC mergers** (`11` HDF5 streams) | `GW150914`, `GW170814`, `GW170817`, `GW190521` (`352` detector-s) |
| **Space Weather & Exoplanets** | **`168 h` GOES-18/Kp + `51.3 h` RTSW + `501` planets** | NOAA SWPC live feeds + NASA Exoplanet Archive TAP (`400` transit spectra) |
| **Automated Verification** | **`7/7` Rust + `26/26` Pytest + `26/26` Invariants** | `cargo test --release`, `uv run pytest -v`, `uv run axiom audit` |
| **AXIOM Auditory Lab** | **`13` signals · `136` audio files (`65 WAV` + `71 MP3`)** | 5 processing variants + spectrograms + `GUIA_DE_ESCUCHA.docx` + WebAudio UI |
| **Knowledge Graph (Graphify)** | **`1,063` nodes · `2,155` edges · `95` communities** | [graphify-out/GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md) |

---

## 🔬 Top Verified Findings

Ordered strictly by **strength of evidence, reproducibility, and scientific follow-up value** (never sensationalism):

| Rank | Experiment | Evidence Origin | Verified Result | Scientific Significance |
| :---: | :---: | :---: | :--- | :--- |
| **1** | **`EXP-025`** | `REAL_OBSERVATION` | **`GW170814` exact triangle closure (`0.0000 ms`)** via PSD-weighted complex inspiral matched filter ($M_c = 27.0\,M_\odot$): `H1-L1 = +6.43 ms`, `V1-H1 = +7.29 ms`, `V1-L1 = +13.72 ms` (`L1 SNR 9.58`, `H1 6.67`, `V1 3.92`). | Resolved Phase II's `-7.08 ms` xcorr residual and matched Abbott et al. (*PRL* 119, 141101, 2017: `~8, 6, 14 ms`). |
| **2** | **`EXP-026`** | `REAL_OBSERVATION` | **Forensic refutation of GBT `OFF-1` (`0012`) spikes:** 6-scan ABACAD counts `ON1=10, OFF1=79, ON2=10, OFF2=0, ON3=10, OFF3=0`; `0` spikes in first `200 s`, **`77.2%` peaking in a ~65 s transient burst (`t=12–13`)**, `0/79` recurring across the other 5 scans (`CV = 1.00`). | Overturned Phase II's premature continuous receiver-birdie label; consistent with transient satellite sidelobe or momentary gain transient requiring baseband/polarization inspection. |
| **3** | **`EXP-028`** | `REAL_OBSERVATION` | **Blind recovery of Tabby's Star (`KIC 8462852`)** real Kepler Q16 FITS dip: **`20.72%` depth (`47.67σ`)** at `BKJD 1519.52` (`138` cadences `> 1.5%`, asymmetry `1.03`), plus `GW170817` (`H1 11.44`, `L1 14.01`) and `GW190521` (`H1 6.58`, `L1 9.27`). | Independently validates optical + multi-messenger pipelines on real NASA MAST and GWOSC datasets alongside explicitly labeled historical reconstructions (`Wow!`, `BLC1`, `FRB 121102` vs `Peryton`). |
| **4** | **`EXP-050`** | `REAL_OBS + INJECTION` | **Reserved `ON-3`/`OFF-3` paired bootstrap:** Unsupervised `AXIOM Cortex` (`AUC = 0.947`) significantly beats `Linear Dedrift` (`0.713`, `ΔAUC = +0.233`, **`p = 0.001`**); fixed `OFF-2` threshold triggers `80/80` FPs on `OFF-3` (Poisson 95% upper bound `1,187.6 FA/hr`). | Demonstrates both statistically significant ML gain and real cross-pointing background shift, refuting claims of true zero false-alarm rates from short exposures. |
| **5** | **`EXP-035..037`** | `PHYSICAL_SIMULATION` | **`NEXUS-SSH` multi-seed digital protocol** (Resonant QPSK + Full-Duplex local echo cancellation + Hamming(7,4) + CRC-8 across 5 seeds × 32 random bits): **`0.00%` BER, `100%` CRC, `0.2286 bits/sim-s`** coupled vs **`46.88%` post-FEC BER & `0.0%` CRC** at $\varepsilon = 0$. | Advances Phase II's channel (`0.190 b/s`, `12.5% BER`) with zero leakage under adversarial null control ($\varepsilon = 0$). |
| **6** | **`EXP-044/045`** | `PHYSICAL_SIMULATION` | **Zero-shot biosignatures on `n = 150` independent photochemical ODE worlds** (`12%` retrieval noise): Context-aware formula **`ROC-AUC = 1.000`** vs Naive Gibbs `0.526`, Earth-O₂ `0.415`, Hot-H₂ `0.537`, Cryo-Anaerobe `0.796`. | Proves out-of-distribution generalization against abiotic UV photolysis and volcanic false positives on an independent forward simulator (Tier 2). |
| **7** | **`EXP-042`** | `PHYSICAL_SIMULATION` | **Lindblad quantum capacity & GJW no-signaling:** Capacity decays monotonically `1.000 → 0.00024 qubits` ($\gamma = 0 \to 4$); GJW mutual information at $g = 0$ is **`1.33 × 10⁻¹⁵ bits`**. | Enforces exact CPTP positivity, trace conservation, and strict relativistic no-signaling bounds. |

---

## 🖼️ Visual Evidence (Real Experimental Plots)

All figures below are generated directly from measured experimental runs in `results/figures/` (zero illustrative mockups):

<table>
  <tr>
    <td width="50%">
      <img src="results/figures/exp_025_gw170814_closure_fix.png" alt="EXP-025 GW170814 Exact Triangle Closure"/>
      <p align="center"><sub><b>EXP-025 (Real LIGO/Virgo):</b> PSD-weighted matched filter on GW170814 achieving exact <code>0.0000 ms</code> triangle closure across L1, H1, and V1.</sub></p>
    </td>
    <td width="50%">
      <img src="results/figures/exp_026_off1_48_spikes_forensics.png" alt="EXP-026 GBT OFF-1 Spike Burst Forensics"/>
      <p align="center"><sub><b>EXP-026 (Real GBT ABACAD):</b> Forensic time-bin histogram proving the 79 OFF-1 spikes erupted in a single ~65 s burst at <code>t=12–13</code> with 0/79 recurrence.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="results/figures/exp_028_tabbys_star_real_kepler.png" alt="EXP-028 Tabby's Star Real Kepler Q16"/>
      <p align="center"><sub><b>EXP-028 (Real NASA MAST Kepler Q16):</b> Blind detection of KIC 8462852's <code>20.72%</code> (<code>47.67σ</code>) asymmetric flux dip across 3,161 cadences.</sub></p>
    </td>
    <td width="50%">
      <img src="results/figures/exp_035_037_nexus_ssh_protocol.png" alt="EXP-035-037 NEXUS-SSH Protocol"/>
      <p align="center"><sub><b>EXP-035–037 (Tier 2 Simulation):</b> NEXUS-SSH Resonant QPSK + Hamming(7,4) + CRC-8 coupled (<code>0.00%</code> BER, <code>100%</code> CRC) vs adversarial null <code>ε=0</code> (<code>0%</code> CRC).</sub></p>
    </td>
  </tr>
</table>

<details>
<summary><b>View additional measured figures (Space Weather <code>EXP-031</code> &amp; Independent ODE Biosignatures <code>EXP-044/045</code>)</b></summary>
<br/>
<table>
  <tr>
    <td width="50%">
      <img src="results/figures/exp_031_cross_observatory_spaceweather.png" alt="EXP-031 Real NOAA Space Weather Lagged Correlation"/>
      <p align="center"><sub><b>EXP-031 (Real NOAA SWPC):</b> 0–48 h lagged GOES-18 X-ray vs Kp correlation yielding an honest null (<code>r = 0.310</code>, <code>p_bonferroni = 1.000</code>).</sub></p>
    </td>
    <td width="50%">
      <img src="results/figures/exp_044_045_independent_ode_bios.png" alt="EXP-044-045 Independent Photochemical ODE Biosignatures"/>
      <p align="center"><sub><b>EXP-044/045 (Tier 2 Simulation):</b> Zero-shot context-aware biosignatures (<code>AUC = 1.000</code>) vs Naive Gibbs (<code>0.526</code>) and 3 biased observer models.</sub></p>
    </td>
  </tr>
</table>
</details>

---

## 🧪 Honest Negative & Refuted Results

In scientific instrumentation, negative and refuted findings are often more valuable than positive ones:

- **Zero unresolved extraterrestrial signals (`EXP-010`, `EXP-026`):** Across `5.66M` fine X-band GBT channels, Voyager 1 (`AX-RF-000001`) was blindly confirmed in `ON1`/`ON2`/`ON3` while zero non-human technosignature candidates remained.
- **Lagged Space Weather Null (`EXP-031`):** Across `56` aligned 3-hour buckets (`17` lags from `0–48 h`), peak correlation between real `GOES-18` X-rays and geomagnetic `Kp` was `r = 0.310` (`p_local = 0.142`, **`p_bonferroni = 1.000`**), reflecting the physical necessity of southward IMF $B_z$ and CME speed rather than X-ray flux alone.
- **Fixed-Threshold Domain Shift (`EXP-050`):** Transferring a 95% threshold calibrated on `OFF-2` directly onto reserved `OFF-3` fired `80/80` false alarms, proving that real radio backgrounds shift between pointings and adaptive per-scan calibration is mandatory.
- **RFI Discrimination (`EXP-028`):** Reconstructed `BLC1` intermodulation comb (`CV = 0.0`) and terrestrial `Peryton` ($R^2 = 0.954$ to $\nu^{-2}$) were cleanly separated from astrophysical `FRB 121102` ($R^2 = 1.000$, $\text{DM} = 557\,\text{pc cm}^{-3}$).

---

## 🏗️ System Architecture

![PROJECT AXIOM Hybrid Rust + Python Architecture](docs/assets/axiom-architecture.svg)

### Core Modules

| Layer | Module | Responsibility |
| :--- | :--- | :--- |
| **Rust Core** (`rust/src/`) | `spectrum.rs`, `genesis.rs`, `nexus.rs`, `continuum.rs` | Rayon parallel Doppler de-drifting, FFT/PSD, I/Q check, 4th-order Yoshida symplectic Klein-Gordon PDE, coupled 2-sector field bridge, RK4 Schwarzschild geodesics & Morris-Thorne NEC violation auditing. |
| **Observational Forensics** | `atlas.py`, `phase3_audit.py`, `historical_lab.py`, `unknown_signals.py` | SHA-256 dataset ingestion, `GW170814` matched-filter closure, 6-scan GBT ABACAD forensics, Kepler Q16 photometry, Hilbert/Cepstrum/LZ76/DWT OOD detection, NOAA SWPC lagged space-weather analysis. |
| **Physics & Astrobiology** | `nexus_ssh.py`, `quantum.py`, `bios_v3.py`, `beyond.py`, `discovery.py` | Resonant QPSK + Hamming(7,4) + CRC-8 full-duplex portal protocol, Lindblad capacity & GJW no-signaling, independent photochemical ODE worlds, Fisher observability horizons, blind SINDy recovery, 7-role Scientific Committee. |
| **Observatory & Audio** | `observatory.py`, `auditory_lab.py`, `ecosystem/astrocontrol_server.py` | Local web observatory (`http://127.0.0.1:8765`), WebAudio scientific player (0.25x–2x speed, biquad filters, live FFT), 11-folder WAV+MP3 generator, live 50-antenna 86-byte TCP bridge (`127.0.0.1:9000`), audited `omnisky-miner` adapter. |

---

## 🎧 AXIOM Auditory Lab & Live Observatory

**AXIOM Auditory Lab** (`python/axiom/auditory_lab.py`) transforms real scientific measurements — never decorative audio effects — into audibly inspectable multi-variant recordings (**direct, 0.5× slowed, 2× sped, bandpass filtered, and spectral-denoised**) in lossless **WAV** and **MP3**, paired with real spectrograms, metadata cards, `GUIA_DE_ESCUCHA.docx`, and `AXIOM_TOP_SIGNALS.m3u`:

| Epistemic Category | Count | Contents |
| :--- | :---: | :--- |
| **Real Observations (`01`–`07`)** | `10` signals | Clean GBT `OFF-2` thermal baseline, NOAA IMF $B_z$, Tabby's Star Kepler Q16, GOES-18 X-rays, `GW150914`, `GW170814`, `GW170817`, Voyager 1 X-band carrier, GBT `OFF-1` burst spike, GBT high-time-res `.0002` |
| **Unknown Origin (`08`)** | **`0` signals** | Intentionally empty (`README_SIN_FABRICACION.md`) — zero unverified audio fabricated |
| **Historical Reconstruction (`09`)** | `1` signal | Explicitly labeled `[RECONSTRUCCIÓN HISTÓRICA]` `Wow! 1977 (6EQUJ5)` beam profile |
| **Separated Simulations (`10`)** | `2` signals | Strictly separated `AXIOM Nexus` coupled portal ($\varepsilon = 0.40$) & `AXIOM Genesis` Klein-Gordon wavepacket |
| **Curated Highlights (`11`)** | `6` MP3 picks | Top curated signals referenced in `AXIOM_TOP_SIGNALS.m3u` |

---

## ⚖️ Epistemic Governance

Every candidate, registry entry (`registry/phenomena_registry.json`), and report enforces **two-dimensional provenance** (`EvidenceOrigin` × `InvestigationStatus`) across three strict tiers:

- **Tier 1 (`REAL_OBSERVATION`)** — Empirical measurements on public archives (Breakthrough Listen GBT, LIGO/Virgo GWOSC, NASA MAST Kepler, NASA Exoplanet Archive, NOAA SWPC).
- **Tier 2 (`PHYSICAL_SIMULATION` / `SIMULATED_INSTRUMENT`)** — Reproducible PDE, Lindblad quantum, photochemical ODE, or virtual-array simulations (`AstroControlSim`) obeying strict conservation laws and null controls ($\varepsilon = 0$, $g = 0$). Never tagged as `REAL_OBSERVATION`.
- **Tier 3 (`EXCLUDED`)** — Uncoupled ($\varepsilon \equiv 0$) or unfalsifiable claims explicitly excluded from empirical inference (`AXIOM Beyond`).

---

## 🚀 Quickstart & Reproducibility

### Prerequisites
- **Python 3.12+** with [`uv`](https://docs.astral.sh/uv/)
- **Rust toolchain (`cargo`)** (stable)
- Optional: `ffmpeg` on `PATH` for MP3 export in `AXIOM Auditory Lab`

### Installation & Full Verification

```powershell
# 1. Clone and install Python dependencies
git clone https://github.com/JackStar6677-1/Axiom.git
cd Axiom
uv sync

# 2. Build & test the pure-Rust physics/signal engine
$env:CARGO_BUILD_JOBS = "4"
Push-Location rust ; cargo test --release ; cargo build --release ; Pop-Location

# 3. Run full Python test suite (26/26) & scientific invariant audit (26/26)
uv run pytest -v
uv run axiom audit
```

### Unified Operational Scripts (Windows PowerShell)

All local services are user-controlled with **zero persistent OS startup services**:

```powershell
.\START_OBSERVATORY.ps1        # Start AstroControl TCP (:9000) + AXIOM Observatory Web (http://127.0.0.1:8765)
.\STATUS_OBSERVATORY.ps1       # Inspect live ports, Rust binary, and SHA-256 dataset manifest
.\RESTART_OBSERVATORY.ps1      # Cleanly restart all local services
.\STOP_OBSERVATORY.ps1         # Stop all observatory background processes cleanly

.\RUN_RESEARCH_CAMPAIGN.ps1    # Re-run Phase III campaign (EXP-025..050) + Auditory Lab generation
.\EXPORT_RESEARCH_PACKAGE.ps1  # Build organized ~/Desktop/AXIOM/ library, DOCX papers & review ZIP
.\RESUME_RESEARCH.ps1          # Print latest campaign status, audit health, and next steps
```

### Cross-Platform CLI (Linux / macOS / Windows)

```bash
uv run axiom status           # Check binary, environment, and tracked datasets
uv run axiom fetch-data       # Download real public scientific datasets with SHA-256 verification
uv run axiom run-experiments  # Run Phase I empirical & computational suite (EXP-001..005)
uv run axiom run-phase2       # Run Phase II campaign (EXP-006..024)
uv run python scripts/run_phase3_campaign.py  # Run Phase III EVENT HORIZON (EXP-025..050)
uv run axiom observatory      # Launch local data-backed web UI on http://127.0.0.1:8765
```

---

## 📁 Repository Layout

```text
Axiom/
├── rust/                     # Pure-Rust high-performance engine (axiom_core + axiom-cli)
├── python/axiom/             # 15+ scientific modules, Auditory Lab, Observatory & Ecosystem bridges
├── tests/                    # 26 automated regression, physics-invariant & protocol tests
├── scripts/                  # Campaign orchestrators, DOCX paper & Desktop package builders
├── observatory/              # Interactive 8-tab Observatory web UI + WebAudio scientific player
├── registry/                 # Persistent Phenomena & Anomaly Registry (phenomena_registry.json)
├── results/                  # Measured JSON campaign artifacts & publication plots (EXP-001..050)
├── evidence/                 # Per-candidate forensic bundles (AX-RF-000001..000009)
├── reports/                  # Markdown technical audits & methodology reports
├── docs/assets/              # Custom vector SVG banner, telemetry dashboard & architecture diagram
├── graphify-out/             # Code & knowledge graph (1,063 nodes · 2,155 edges · 95 communities)
├── data/manifest.json        # SHA-256 provenance manifest for 29 real public datasets
└── *_OBSERVATORY.ps1         # 7 unified, controllable Windows operational launchers
```

> **Note on large raw data:** Multi-megabyte scientific binaries (`.h5`, `.hdf5`, `.fits`, `.wav`, `.mp3`) are intentionally excluded from Git via `.gitignore` and reproduced deterministically via `uv run axiom fetch-data` and `data/manifest.json`.

---

## 📖 Citation & License

This project is released under the [MIT License](LICENSE). All research drafts and Word reports generated by AXIOM are explicitly marked as **non-peer-reviewed computational research drafts**.

```bibtex
@software{jackstar_project_axiom_2026,
  author       = {JackStar Systems},
  title        = {PROJECT AXIOM: Autonomous Scientific Discovery, Real Anomaly Forensics, Auditory Lab, and Computational Physics Framework},
  version      = {0.3.0},
  year         = {2026},
  url          = {https://github.com/JackStar6677-1/Axiom}
}
```
