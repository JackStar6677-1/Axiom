# PROJECT AXIOM — Master Architecture Plan (`AXIOM_MASTER_PLAN.md`)

**Title:** *PROJECT AXIOM: Computational Research of Information, Hidden Interactions, and Spacetime*

## 1. System Architecture

PROJECT AXIOM uses a **hybrid Rust + Python architecture** designed for deterministic numerical rigor and rapid scientific iteration on consumer hardware:
- **Rust High-Performance Core (`rust/src/`)**: Pure-Rust crates (`rayon`, `rustfft`, `rand`, `serde`, `clap`) compiled to `axiom-cli.exe` for parallel Doppler de-drifting, Spectral Kurtosis, Welch PSD, I/Q SDR checks, 4th-order Yoshida Klein-Gordon lattice integration, two-sector coupled field simulation, and 4D pseudo-Riemannian RK4 geodesic auditing.
- **Python Scientific Layer (`python/axiom/`)**: Streams real HDF5/TAP/GWOSC datasets, performs exact open-quantum Lindblad evolution (`scipy.linalg.expm`), constrained thermodynamic Gibbs minimization (`scipy.optimize`), and unsupervised anomaly detection (`scikit-learn`).
- **Binary IPC Bridge (`python/axiom/bridge.py`)**: Exchanges contiguous little-endian `float32`/`float64` `.bin` buffers + `.json` metadata with `axiom-cli.exe`, avoiding fragile C-ABI HDF5/BLAS linker dependencies on Windows.

```mermaid
flowchart LR
    A["AXIOM Atlas (HDF5 / TAP / GWOSC / HTTP Range)"] --> B["AXIOM Spectrum (PFB Conditioning / Whitening / Dedrift)"]
    B --> C["AXIOM Cortex (Unsupervised Ensemble & Blind Physicist Agent)"]
    D["AXIOM Genesis (Symplectic Klein-Gordon Lattice)"] --> E["AXIOM Nexus (Coupled Two-Sector Portal & Resonant Bridge)"]
    E --> C
    F["AXIOM Quantum (Lindblad / Dark Photon / 8-Qubit GJW)"] --> E
    G["AXIOM Bios (Gibbs Disequilibrium & Gray-Scott)"] --> C
    H["AXIOM Continuum (Schwarzschild & Morris-Thorne NEC Audit)"] --> E
```

## 2. The Eight Interoperable Modules

| Module | Implementation | Primary Responsibility |
|---|---|---|
| **AXIOM Atlas** | `python/axiom/atlas.py` | Streaming open-science ingestion, SHA-256 provenance ledger (`data/manifest.json`), Bitshuffle/LZ4 HDF5 slicing, Parquet export. |
| **AXIOM Spectrum** | `rust/src/spectrum.rs`, `python/axiom/spectrum.py` | GBT PFB DC-spike masking & bandpass flattening, parallel Doppler de-drifting, Spectral Kurtosis, Setigen-style blind injection, LIGO strain whitening, baseband I/Q SDR check. |
| **AXIOM Cortex** | `python/axiom/cortex.py` | 12D physics-agnostic feature extractor (Shannon/Rényi-2/Bandt-Pompe permutation entropy, SVD concentration, Gini, SK, dedrift SNR), unsupervised background-only ensemble, `BlindPhysicistAgent`. |
| **AXIOM Quantum** | `python/axiom/quantum.py` | Exact Lindblad superoperator solver, double-slit $V^2+D^2 \le 1$, dark-photon kinetic-mixing regeneration, 8-qubit Gao-Jafferis-Wall wormhole scrambling channel. |
| **AXIOM Genesis** | `rust/src/genesis.rs`, `python/axiom/genesis.py` | 4th-order Yoshida symplectic nonlinear Klein-Gordon lattice solver, CFL enforcement, dispersion $\omega(k)$ verification, Noether energy & light-cone causality audit. |
| **AXIOM Bios** | `python/axiom/bios.py` | Constrained 8-species Gibbs free energy minimization conserving C/H/O/N, 3-observer bias benchmark, Gray-Scott dissipative morphogenesis. |
| **AXIOM Nexus** | `rust/src/nexus.rs`, `python/axiom/nexus.py` | Joint Hamiltonian two-sector portal simulator, Schreiber Transfer Entropy $T_{B\to A}$, mutual information, and active resonant normal-mode bridge sweep. |
| **AXIOM Continuum** | `rust/src/continuum.rs`, `python/axiom/continuum.py` | 4th-order numerical Christoffel symbols + RK4 null geodesics in Schwarzschild & Morris-Thorne metrics, Null Energy Condition (NEC) exotic-matter audit. |

## 3. Tensor & Data Representation

Radio-astronomical and interferometric observables are modeled as multi-dimensional tensors:
$$D[t, f, b, p] \in \mathbb{C}$$
where $t$ indexes time integrations, $f$ frequency channels, $b$ antenna baselines, and $p$ polarization correlations. For single-dish GBT filterbank data (`voyager1_gbt_2020.h5`), $D$ reduces to real Stokes-I power $P[t, f] \in \mathbb{R}_{\ge 0}$ with shape `(16, 1048576)`.

## 4. Long-Term Roadmap

| Version | Milestone | Current Status |
|---|---|---|
| `0.1` | Ingest & process real radioastronomy, exoplanet, and LIGO datasets | **Completed** |
| `0.2` | Blind anomaly detection & multi-family signal recovery (`AXIOM Cortex`) | **Completed** |
| `0.3` | Physical RTL-SDR / HackRF live I/Q hardware ingestion | Planned (baseband I/Q loop verified in `v0.1`) |
| `0.4` | Coupled wave & hidden-sector portal simulations (`Genesis` + `Nexus`) | **Completed** |
| `0.5` | Open-quantum Lindblad, dark-photon, and GJW scrambling simulations | **Completed** |
| `0.6` | Emergent inter-sector communication & resonant normal-mode bridge | **Completed** |
| `0.7` | Coupled hidden-sector phase-diagram exploration | **Completed** |
| `0.8` | Pseudo-Riemannian spacetime geometry & NEC auditing (`Continuum`) | **Completed** |
| `1.0` | Reproducible open-science computational research platform | **Foundation Verified (`v0.1.0`)** |


## 5. Phase II Ecosystem Additions (`JackStar Observatory — Powered by AXIOM`)

- **Module 9 — `AXIOM Discovery` (`python/axiom/discovery.py`):** Autonomous `OBSERVE → DETECT → HYPOTHESIZE → SIMULATE → REFUTE → REFINE` loop with SINDy blind equation discovery, evolutionary optimization, checkpointing, and negative-result archival.
- **`AXIOM Explain` (`python/axiom/explain.py`):** Multi-hypothesis competing explanation engine, Sidak/Bonferroni look-elsewhere correction, and Section-12 Evidence Contract directory writer (`evidence/`).
- **`AXIOM Observatory` (`python/axiom/observatory.py`, `observatory/index.html`):** Real data-backed local web UI with live `psutil` hardware telemetry, real WAV sonification (`python/axiom/sonification.py`), 50-antenna UV synthesis visualization, and strict visual provenance badges.
- **Audited Ecosystem Adapters (`python/axiom/ecosystem/`):** Pinned integration with `omnisky-miner` (`30b7eda5`) and `AstroControlSim` (`994787d4`) eliminating 5 real integrity bugs without modifying upstream remotes.
