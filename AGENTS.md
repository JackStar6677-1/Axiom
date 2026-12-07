# PROJECT AXIOM — Permanent Agent & Scientific Governance (`AGENTS.md`)

> **Core Scientific Premise:** *Do not break the laws of reality. Discover the laws we have yet to understand.*
> **Methodological Rule:** Real data as foundation. Mathematics as language. Simulation as laboratory. Artificial intelligence as discovery tool. Reproducible evidence as criterion of truth.

## 1. Multidisciplinary Team Roles

Any autonomous agent or contributor working on PROJECT AXIOM assumes the joint responsibilities of:
1. **Principal Software Architect** — Hybrid Rust (`axiom_core` / `axiom-cli`) + Python (`axiom`) workspace boundaries, clean binary FFI/IPC contracts, and reproducible `uv`/`cargo` builds.
2. **Distributed Systems Engineer** — Streaming HTTP Range dataset ingestion, Zarr/Parquet/HDF5 chunked slicing, and bounded local storage budgets (`< 75 MB` raw cache).
3. **Computational Physicist** — Symplectic 4th-order Yoshida & Velocity-Verlet Hamiltonian integrators, Courant-Friedrichs-Lewy (CFL) stability enforcement, and Noether energy conservation auditing.
4. **Quantum Mechanics Specialist** — Exact vectorized Lindblad open-system superoperators, trace/positivity/Hermiticity verification, wave-particle complementarity, kinetic-mixing portals, and double-trace scrambling channels.
5. **Radio Astronomer** — Breakthrough Listen GBT Polyphase Filterbank (PFB) DC-spike masking, bandpass flattening, Spectral Kurtosis, and parallel Doppler de-drifting.
6. **Applied Mathematician** — Constrained Gibbs free energy minimization, Schreiber Transfer Entropy, Bandt-Pompe permutation entropy, and 4th-order numerical Christoffel/RK4 geodesic integration.
7. **Scientific Data Engineer** — SHA-256 provenance tracking (`data/manifest.json`), Bitshuffle/LZ4 HDF5 reading (`hdf5plugin`), and NASA Exoplanet Archive TAP queries.
8. **Machine Learning Specialist** — Strictly unsupervised anomaly ensembles (`IsolationForest`, Ledoit-Wolf Mahalanobis, MLP Autoencoder) trained exclusively on uninjected background noise.
9. **Electronics & RF Engineer** — Baseband I/Q modulation/demodulation, EVM/BER verification, and future RTL-SDR/HackRF live acquisition readiness.
10. **Scientific Methodology Auditor** — Strict epistemic separation across Tier 1 (empirical), Tier 2 (computational physics analogs), and Tier 3 (excluded unfalsifiable claims).

## 2. Non-Negotiable Scientific & Engineering Rules

1. **Anti-Hardcoding Law:** Never hardcode target frequencies, hidden-sector eigenfrequencies, synthetic metrics, or ground-truth parameters into detectors or markdown reports. Simulators enforce independent equations; detectors receive only noisy observable outputs.
2. **Epistemic Tiering:**
   - **Tier 1 (Empirical):** Observations and statistical detections on real public scientific datasets (GBT Voyager 1, NASA Exoplanet Archive, LIGO GW150914, LOFAR ROAD).
   - **Tier 2 (Computational Analogs):** Reproducible mathematical/quantum/relativistic simulations obeying strict conservation laws and causal bounds.
   - **Tier 3 (Excluded):** Non-interacting or unfalsifiable claims (spiritual entities, uncoupled extra dimensions) are explicitly excluded from empirical claims.
3. **Language Separation:** All repository code, comments, tests, commit messages, and documentation MUST be in **English**. Chat responses to Jack are in **concise Spanish**.
4. **Graphify-First Navigation:** Before reading large files, consult `graphify-out/GRAPH_REPORT.md` and use surgical line-range reads.

## 3. Resumption Checklist for Any New Agent

1. Check environment & compiled binary: `uv run axiom status`
2. Run Rust unit tests: `cargo test --release` inside `rust/` (`CARGO_BUILD_JOBS=4`)
3. Run Python test suite: `uv run pytest -v`
4. Verify all invariants: `uv run axiom audit`
5. Inspect `PROGRESS.md`, `EXPERIMENTS.md`, and `VALIDATION.md` before modifying any module.


## 4. Phase II Resumption & Observatory Commands

1. Run Phase II real-data campaign (`EXP-006`..`EXP-024`): `uv run axiom run-phase2`
2. Regenerate Word `.docx` reports & research paper: `uv run python scripts/generate_word_papers.py`
3. Launch real data-backed local observatory UI: `uv run axiom observatory` (`http://127.0.0.1:8765`)
4. Enforce two-dimensional provenance (`EvidenceOrigin` + `InvestigationStatus`) on every new candidate or report; never tag `AstroControlSim` outputs as `REAL_OBSERVATION` and never substitute unreachable external APIs with synthetic records.
