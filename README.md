<div align="center">

![PROJECT AXIOM — EVENT HORIZON Banner](docs/assets/axiom-banner.svg)

<br/>

[![CI](https://github.com/JackStar6677-1/Axiom/actions/workflows/ci.yml/badge.svg)](https://github.com/JackStar6677-1/Axiom/actions/workflows/ci.yml)
[![Release Binaries](https://github.com/JackStar6677-1/Axiom/actions/workflows/release.yml/badge.svg)](https://github.com/JackStar6677-1/Axiom/releases)
[![Version](https://img.shields.io/badge/version-v0.5.0%20SPECTRAL%20FRONTIER-0ea5e9?style=flat-square)](PROGRESS.md)
[![Rust](https://img.shields.io/badge/Rust-axiom__core%20(7%2F7)-ea580c?style=flat-square&logo=rust&logoColor=white)](rust/Cargo.toml)
[![Python](https://img.shields.io/badge/Python-3.12%2B%20(50%2F50)-3776ab?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Invariants](https://img.shields.io/badge/invariants-29%2F29%20verified-10b981?style=flat-square)](VALIDATION.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569?style=flat-square)](LICENSE)

<p>
  <strong>Autonomous Scientific Discovery, Real Anomaly Forensics, Auditory Lab &amp; Computational Physics Framework</strong>
</p>

<p>
  <a href="#scientific-telemetry-and-benchmarks">Benchmarks</a> ·
  <a href="#top-verified-findings">Key Findings</a> ·
  <a href="#visual-evidence-measured-experimental-plots">Visual Evidence</a> ·
  <a href="#honest-negative-and-refuted-results">Negative Results</a> ·
  <a href="#system-architecture">Architecture</a> ·
  <a href="#axiom-auditory-lab-and-live-observatory">Auditory Lab</a> ·
  <a href="#quickstart-linux-macos-and-windows">Quickstart</a> ·
  <a href="#prebuilt-binaries-and-windows-exe-builder">Binaries &amp; EXE</a>
</p>

</div>

---

## Overview

**PROJECT AXIOM** (*JackStar Observatory — Event Horizon*) is a hybrid **Rust + Python** research framework built to investigate real radio-astronomy, gravitational-wave, photometric, and space-weather archives alongside strictly separated computational physics simulations.

> **Guiding Principle:** *Do not break the laws of reality. Discover the laws we have yet to understand.*  
> **Verification Standard:** *Real data as foundation. Mathematics as language. Simulation as laboratory. Reproducible evidence as criterion of truth.*

- **Independent CI verification:** Every push runs **GitHub Actions CI** on clean `ubuntu-latest` and `windows-latest` runners, compiling `axiom-cli` from scratch and executing `cargo test --release` (7/7), `AXIOM_REQUIRE_RUST=1 uv run pytest -v` (50/50), and `uv run axiom audit` (29/29 invariants).
- **Zero fabricated detections:** AXIOM reports **0 confirmed extraterrestrial technosignatures** across `5.66M` real Green Bank Telescope channels, leaves `08_Origen_Desconocido/` empty of synthetic audio, and records unreachable external APIs in `data/manifest.json` without substitution.
- **Documented self-correction:** Phase III audited and overturned premature Phase II conclusions — resolving `GW170814` arrival-lag closure (`-7.08 ms` → `0.0000 ms`), refuting a continuous birdie label on `OFF-1` via time-bin burst forensics, and exposing real cross-pointing background shift (`80/80` FPs) to reject uncalibrated `"0.00 FA/hr"` claims.

---

## Scientific Telemetry and Benchmarks

![PROJECT AXIOM Verified Scientific Metrics Dashboard](docs/assets/axiom-metrics.svg)

| Dimension | Measured Value | Provenance / Verification |
| --- | --- | --- |
| **Real Public Data Ingested** | **`324.26 MB`** (`29` SHA-256 datasets) | [data/manifest.json](data/manifest.json) (`4` unreachable APIs logged) |
| **Radio Astronomy Exposure** | **`5,662,320` fine GBT X-band channels** | `6-scan ABACAD` (`0011`–`0016`, `29.2 min`) + `2` high-time-res `.0002` scans |
| **Space Optical Photometry** | **`2,060.18 hours`** (`85.84 days`, `3,161` cadences) | Real NASA MAST Kepler Q16 FITS (`KIC 8462852` / Tabby's Star) |
| **Gravitational-Wave Events** | **`4` real GWOSC mergers** (`11` HDF5 streams) | `GW150914`, `GW170814`, `GW170817`, `GW190521` (`352` detector-s) |
| **Space Weather & Exoplanets** | **`168 h` GOES-18/Kp + `51.3 h` RTSW + `501` planets** | NOAA SWPC live feeds + NASA Exoplanet Archive TAP (`400` transit spectra) |
| **Phase IV: THE UNSEEN (`EXP-053`..`064`)** | **`116` new real obs across `5` instruments + `6,476` exoplanets** | GBT, Parkes, TESS, Kepler, LIGO/Virgo · `12/12` adversarial refutation PASS |
| **Phase V: SPECTRAL FRONTIER (`EXP-065`..`090`)** | **`540` new TESS stars · `24` real exoplanet atmospheres · `8` fine-res `2.79 Hz` scans** | `1,898` NASA spectra · `33` super-iron catalog audits · isolated `NEXUS v3` · `14/14` refutation PASS |
| **Automated CI Verification** | **`7/7` Rust + `50/50` Pytest + `29/29` Invariants** | Verified on clean Ubuntu & Windows GitHub Actions runners |
| **AXIOM Auditory Lab** | **`13` signals · `136` audio files (`65 WAV` + `71 MP3`)** | 5 processing variants + spectrograms + `GUIA_DE_ESCUCHA.docx` + WebAudio UI |
| **Code & Knowledge Graph** | **`1,063` nodes · `2,155` edges · `95` communities** | [graphify-out/GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md) |

---

## Top Verified Findings

Ordered strictly by **strength of evidence, reproducibility, and follow-up value**:

| Rank | Experiment | Evidence Origin | Verified Result | Scientific Significance |
| :---: | :---: | :---: | :--- | :--- |
| **1** | **`EXP-051`** | `REAL_OBSERVATION` | **AXIOM GEOLOCATOR resolution of `AX-RF-OFF1-BURST` (`OFF-1`):** True GBT pointing verified `+1.000° N` of Voyager 1 (`RA 258.1687°, DEC +13.4038°`); BLP23 GUPPI RAW HTTP Range proves flat `+238–258%` unpolarized surge across `187.5 MHz` (`P_R/P_L` const `<1.3%`) decaying across `OFF1→ON2→OFF2` during ERA5 rain (`2.0 mm/h`, `96%` clouds); time-row variance normalization removes **100% of the 79 spikes (`0` channels `≥6σ`)** while keeping Voyager 1 intact (`0` July 2020 SGP4 sats `<1°`). | End-to-end astronomical forensics uniting dual-pol raw I/Q, 858 July 2020 TLEs, JPL Horizons, MAST/HEASARC catalogs, and ERA5 weather to solve an open anomaly cleanly. |
| **2** | **`EXP-025`** | `REAL_OBSERVATION` | **`GW170814` exact triangle closure (`0.0000 ms`)** via PSD-weighted complex inspiral matched filter ($M_c = 27.0\,M_\odot$): `H1-L1 = +6.43 ms`, `V1-H1 = +7.29 ms`, `V1-L1 = +13.72 ms` (`L1 SNR 9.58`, `H1 6.67`, `V1 3.92`). | Resolved Phase II's `-7.08 ms` xcorr residual and matched Abbott et al. (*PRL* 119, 141101, 2017: `~8, 6, 14 ms`). |
| **3** | **`EXP-028`** | `REAL_OBSERVATION` | **Blind recovery of Tabby's Star (`KIC 8462852`)** real Kepler Q16 FITS dip: **`20.72%` depth (`47.67σ`)** at `BKJD 1519.52` (`138` cadences `> 1.5%`, asymmetry `1.03`), plus `GW170817` (`H1 11.44`, `L1 14.01`) and `GW190521` (`H1 6.58`, `L1 9.27`). | Independently validates optical and multi-messenger pipelines on real NASA MAST and GWOSC datasets alongside explicitly labeled historical reconstructions (`Wow!`, `BLC1`, `FRB 121102` vs `Peryton`). |
| **4** | **`EXP-050`** | `REAL_OBS + INJECTION` | **Reserved `ON-3`/`OFF-3` paired bootstrap:** Unsupervised `AXIOM Cortex` (`AUC = 0.947`) significantly beats `Linear Dedrift` (`0.713`, `ΔAUC = +0.233`, **`p = 0.001`**); fixed `OFF-2` threshold triggers `80/80` FPs on `OFF-3` (Poisson 95% upper bound `1,187.6 FA/hr`). | Demonstrates both statistically significant ML gain and real cross-pointing background shift, refuting claims of true zero false-alarm rates from short exposures. |
| **5** | **`EXP-035..037`** | `PHYSICAL_SIMULATION` | **`NEXUS-SSH` multi-seed digital protocol** (Resonant QPSK + Full-Duplex local echo cancellation + Hamming(7,4) + CRC-8 across 5 seeds × 32 random bits): **`0.00%` BER, `100%` CRC, `0.2286 bits/sim-s`** coupled vs **`46.88%` post-FEC BER & `0.0%` CRC** at $\varepsilon = 0$. | Improves on Phase II's channel (`0.190 b/s`, `12.5% BER`) with zero leakage under adversarial null control ($\varepsilon = 0$). |
| **6** | **`EXP-044/045`** | `PHYSICAL_SIMULATION` | **Zero-shot biosignatures on `n = 150` independent photochemical ODE worlds** (`12%` retrieval noise): Context-aware formula **`ROC-AUC = 1.000`** vs Naive Gibbs `0.526`, Earth-O₂ `0.415`, Hot-H₂ `0.537`, Cryo-Anaerobe `0.796`. | Proves out-of-distribution generalization against abiotic UV photolysis and volcanic false positives on an independent forward simulator (Tier 2). |
| **7** | **`EXP-042`** | `PHYSICAL_SIMULATION` | **Lindblad quantum capacity & GJW no-signaling:** Capacity decays monotonically `1.000 → 0.00024 qubits` ($\gamma = 0 \to 4$); GJW mutual information at $g = 0$ is **`1.33 × 10⁻¹⁵ bits`**. | Enforces exact CPTP positivity, trace conservation, and strict relativistic no-signaling bounds. |

---

## Visual Evidence (Measured Experimental Plots)

All figures below are direct outputs from measured runs stored under `results/figures/`:

<table>
  <tr>
    <td width="50%">
      <img src="results/figures/exp_025_gw170814_closure_fix.png" alt="EXP-025 GW170814 Exact Triangle Closure"/>
      <p align="center"><sub><b>EXP-025 (Real LIGO/Virgo):</b> PSD-weighted matched filter on GW170814 achieving exact <code>0.0000 ms</code> triangle closure across L1, H1, and V1.</sub></p>
    </td>
    <td width="50%">
      <img src="results/figures/exp_051_geolocator_off1_forensics.png" alt="EXP-051 AXIOM GEOLOCATOR Resolution of OFF-1"/>
      <p align="center"><sub><b>EXP-051 (AXIOM GEOLOCATOR):</b> 6-scan broadband surge (3.80×), flat 187.5 MHz BLP23 dual-pol Stokes, zero narrowband hits after time-norm, and July 2020 SGP4 satellites.</sub></p>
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
<summary><b>Additional measured plots (Space Weather <code>EXP-031</code> &amp; Independent ODE Biosignatures <code>EXP-044/045</code>)</b></summary>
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

## Honest Negative and Refuted Results

- **Zero unresolved extraterrestrial signals (`EXP-010`, `EXP-026`):** Across `5.66M` fine X-band GBT channels, Voyager 1 (`AX-RF-000001`) was blindly confirmed in `ON1`/`ON2`/`ON3` while zero non-human technosignature candidates remained.
- **Lagged space-weather null (`EXP-031`):** Across `56` aligned 3-hour buckets (`17` lags from `0–48 h`), peak correlation between real `GOES-18` X-rays and geomagnetic `Kp` was `r = 0.310` (`p_local = 0.142`, **`p_bonferroni = 1.000`**), reflecting the physical requirement of southward IMF $B_z$ and CME speed rather than X-ray flux alone.
- **Fixed-threshold domain shift (`EXP-050`):** Transferring a 95% threshold calibrated on `OFF-2` directly onto reserved `OFF-3` fired `80/80` false alarms, proving that real radio backgrounds shift across pointings and per-scan adaptive calibration is required.
- **RFI discrimination (`EXP-028`):** Reconstructed `BLC1` intermodulation comb (`CV = 0.0`) and terrestrial `Peryton` ($R^2 = 0.954$ to $\nu^{-2}$) were cleanly separated from astrophysical `FRB 121102` ($R^2 = 1.000$, $\text{DM} = 557\,\text{pc cm}^{-3}$).

---

## System Architecture

![PROJECT AXIOM Hybrid Rust + Python Architecture](docs/assets/axiom-architecture.svg)

| Layer | Module | Responsibility |
| :--- | :--- | :--- |
| **Rust Core** (`rust/src/`) | `spectrum.rs`, `genesis.rs`, `nexus.rs`, `continuum.rs` | Rayon parallel Doppler de-drifting, FFT/PSD, I/Q check, 4th-order Yoshida symplectic Klein-Gordon PDE, coupled 2-sector field bridge, RK4 Schwarzschild geodesics & Morris-Thorne NEC violation auditing. |
| **Observational Forensics** | `atlas.py`, `geolocator.py`, `phase3_audit.py`, `historical_lab.py`, `unknown_signals.py` | SHA-256 dataset ingestion, **AXIOM GEOLOCATOR** (GUPPI RAW Range Stokes, SGP4 historical TLEs, JPL Horizons, MAST/HEASARC/ERA5, interactive Sky/Earth/3D maps), `GW170814` matched-filter closure, 6-scan GBT ABACAD forensics, Kepler Q16 photometry, Hilbert/Cepstrum/LZ76/DWT OOD detection. |
| **Physics & Astrobiology** | `atmos.py`, `nexus_ssh.py`, `quantum.py`, `bios_v3.py`, `beyond.py`, `discovery.py` | 36-layer spherical slant-path exoplanet transmission radiative transfer & M-dwarf TLSE Bayesian retrieval (`AXIOM ATMOS`), isolated `NEXUS v3` continuous-field protocol, Lindblad capacity & GJW no-signaling, unbiased non-terrestrial photochemical ODEs (`Bios v5`), blind SINDy recovery & degeneracy auditing. |
| **Observatory & Audio** | `observatory.py`, `auditory_lab.py`, `desktop_entry.py`, `ecosystem/astrocontrol_server.py` | Local web observatory (`http://127.0.0.1:8765`), WebAudio scientific player (0.25×–2× speed, biquad filters, live FFT), 11-folder WAV+MP3 generator, live 50-antenna 86-byte TCP bridge (`127.0.0.1:9000`), audited `omnisky-miner` adapter. |

---

## AXIOM Auditory Lab and Live Observatory

`python/axiom/auditory_lab.py` converts real scientific signals — never decorative audio effects — into audibly inspectable multi-variant recordings (**direct, 0.5× slowed, 2× sped, bandpass filtered, and spectral-denoised**) in lossless **WAV** and **MP3**, paired with spectrograms, metadata cards, `GUIA_DE_ESCUCHA.docx`, and `AXIOM_TOP_SIGNALS.m3u`:

| Epistemic Category | Count | Contents |
| :--- | :---: | :--- |
| **Real Observations (`01`–`07`)** | `10` signals | Clean GBT `OFF-2` thermal baseline, NOAA IMF $B_z$, Tabby's Star Kepler Q16, GOES-18 X-rays, `GW150914`, `GW170814`, `GW170817`, Voyager 1 X-band carrier, GBT `OFF-1` burst spike, GBT high-time-res `.0002` |
| **Unknown Origin (`08`)** | **`0` signals** | Intentionally empty (`README_SIN_FABRICACION.md`) — zero unverified audio fabricated |
| **Historical Reconstruction (`09`)** | `1` signal | Explicitly labeled `[RECONSTRUCCIÓN HISTÓRICA]` `Wow! 1977 (6EQUJ5)` beam profile |
| **Separated Simulations (`10`)** | `2` signals | Strictly separated `AXIOM Nexus` coupled portal ($\varepsilon = 0.40$) & `AXIOM Genesis` Klein-Gordon wavepacket |
| **Curated Highlights (`11`)** | `6` MP3 picks | Top curated signals referenced in `AXIOM_TOP_SIGNALS.m3u` |

---

## Epistemic Governance

Every candidate, registry entry (`registry/phenomena_registry.json`), and report enforces **two-dimensional provenance** (`EvidenceOrigin` × `InvestigationStatus`) across three tiers:

- **Tier 1 (`REAL_OBSERVATION`)** — Empirical measurements on public archives (Breakthrough Listen GBT, LIGO/Virgo GWOSC, NASA MAST Kepler, NASA Exoplanet Archive, NOAA SWPC).
- **Tier 2 (`PHYSICAL_SIMULATION` / `SIMULATED_INSTRUMENT`)** — Reproducible PDE, Lindblad quantum, photochemical ODE, or virtual-array simulations (`AstroControlSim`) obeying strict conservation laws and null controls ($\varepsilon = 0$, $g = 0$). Never tagged as `REAL_OBSERVATION`.
- **Tier 3 (`EXCLUDED`)** — Uncoupled ($\varepsilon \equiv 0$) or unfalsifiable claims explicitly excluded from empirical inference (`AXIOM Beyond`).

---

## Quickstart (Linux, macOS, and Windows)

### Prerequisites
- **Python 3.12+** with [`uv`](https://docs.astral.sh/uv/)
- **Rust toolchain (`cargo`)** to build `axiom-cli` locally — **or** download a prebuilt `axiom-cli` binary from [GitHub Releases](https://github.com/JackStar6677-1/Axiom/releases) into `bin/` (or set `AXIOM_CLI_BIN=/path/to/axiom-cli`).
  > **Running pytest without Rust:** If `axiom-cli` is absent locally, the 6 Rust-bridge tests are automatically skipped (`20 passed, 6 skipped`) with an explicit message rather than crashing. Set `AXIOM_REQUIRE_RUST=1` (as GitHub Actions CI does) to enforce strict `26/26` execution.

### Linux / macOS (`Makefile` + POSIX scripts)

```bash
git clone https://github.com/JackStar6677-1/Axiom.git
cd Axiom

make setup       # uv sync
make build       # Compile rust/target/release/axiom-cli
make test        # Run 7/7 Rust tests + strict 26/26 pytest (AXIOM_REQUIRE_RUST=1)
make audit       # Verify all 26/26 scientific & mathematical invariants

make start       # Start AstroControl TCP (:9000) & Observatory Web (http://127.0.0.1:8765)
make status      # Inspect running services, Rust binary & SHA-256 dataset manifest
make stop        # Stop background processes cleanly
```

### Windows (PowerShell)

```powershell
git clone https://github.com/JackStar6677-1/Axiom.git
cd Axiom
uv sync

# Build & verify Rust engine + Python suite + 26 invariants
$env:CARGO_BUILD_JOBS = "4"
Push-Location rust ; cargo test --release ; cargo build --release ; Pop-Location
$env:AXIOM_REQUIRE_RUST = "1" ; uv run pytest -v
uv run axiom audit

# Controllable local Observatory stack (zero persistent OS startup services)
.\START_OBSERVATORY.ps1
.\STATUS_OBSERVATORY.ps1
.\STOP_OBSERVATORY.ps1
```

---

## Prebuilt Binaries and Windows `.exe` Builder

GitHub Actions (`.github/workflows/release.yml`) automatically builds and publishes verifiable binaries with `SHA256SUMS.txt` on every `v*` tag under [GitHub Releases](https://github.com/JackStar6677-1/Axiom/releases):

- **`AXIOM-Observatory.exe`** — Standalone Windows executable packaging the local Observatory Web UI, 50-antenna `AstroControlSim` TCP bridge, scientific invariant auditor (`audit`), and embedded native Rust `axiom-cli.exe` (no Python or Rust installation required).
- **`axiom-cli-windows-x86_64.exe`** — Native pure-Rust computational CLI for Windows.
- **`axiom-cli-linux-x86_64`** — Native pure-Rust computational CLI for Linux (`x86_64`).

### Build the Windows `.exe` Locally

```powershell
.\scripts\build_exe.ps1
# Produces dist\AXIOM-Observatory.exe, dist\axiom-cli-windows-x86_64.exe, and dist\SHA256SUMS.txt

# Usage of standalone executable:
.\dist\AXIOM-Observatory.exe              # Launch AstroControl (:9000) + Observatory (:8765) & open browser
.\dist\AXIOM-Observatory.exe status       # Verify embedded Rust binary & tracked datasets
.\dist\AXIOM-Observatory.exe audit        # Run all 26/26 scientific & mathematical invariant checks
```

---

## Repository Layout

```text
Axiom/
├── .github/workflows/        # GitHub Actions CI (Ubuntu + Windows) & Release Binary/EXE builder
├── rust/                     # Pure-Rust high-performance engine (axiom_core + axiom-cli)
├── python/axiom/             # Scientific modules, Auditory Lab, Observatory & desktop EXE entry
├── tests/                    # 26 regression, invariant & protocol tests (skip-safe without cargo)
├── scripts/                  # Campaign runners, POSIX scripts (*.sh) & Windows EXE builder
├── observatory/              # Interactive 8-tab Observatory web UI + WebAudio scientific player
├── registry/                 # Persistent Phenomena & Anomaly Registry (phenomena_registry.json)
├── results/                  # Measured JSON campaign outputs & experimental plots (EXP-001..050)
├── evidence/                 # Per-candidate forensic bundles (AX-RF-000001..000009)
├── reports/                  # Markdown technical audits & methodology reports
├── docs/assets/              # Vector SVG banner, telemetry dashboard & architecture diagram
├── graphify-out/             # Code & knowledge graph report (1,063 nodes · 2,155 edges)
├── data/manifest.json        # SHA-256 provenance manifest for 29 real public datasets
├── Makefile                  # Cross-platform build, test, audit & observatory targets
└── *_OBSERVATORY.ps1         # Controllable Windows PowerShell operational launchers
```

> **Storage note:** Large raw observational binaries (`.h5`, `.hdf5`, `.fits`, `.wav`, `.mp3`) are excluded via `.gitignore` and reproduced deterministically via `uv run axiom fetch-data` against `data/manifest.json`. The tracked Git repository stays compact (~22 MB working tree; largest file `4.55 MB`), so Git LFS is not required.

---

## Citation and License

Released under the [MIT License](LICENSE). Research reports generated by AXIOM are explicitly marked as **non-peer-reviewed computational research drafts**.

```bibtex
@software{jackstar_project_axiom_2026,
  author       = {JackStar Systems},
  title        = {PROJECT AXIOM: Autonomous Scientific Discovery, Real Anomaly Forensics, Auditory Lab, and Computational Physics Framework},
  version      = {0.3.0},
  year         = {2026},
  url          = {https://github.com/JackStar6677-1/Axiom}
}
```
