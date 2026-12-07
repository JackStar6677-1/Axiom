# PROJECT AXIOM — Phase II (`v0.2.0`)

**JackStar Observatory — Powered by AXIOM**  
*Autonomous Scientific Discovery, Real Anomaly Investigation & Computational Physics Framework*

> *Do not break the laws of reality. Discover the laws we have yet to understand.*

## Quickstart

```powershell
# 1. Build & test the high-performance Rust engine
$env:CARGO_BUILD_JOBS = "4"
Push-Location rust ; cargo test --release ; cargo build --release ; Pop-Location

# 2. Fetch public datasets & execute Phase I + Phase II campaigns (EXP-001..EXP-024)
uv run axiom fetch-data
uv run axiom run-experiments
uv run axiom run-phase2

# 3. Generate Word (.docx) scientific report (ES) & research paper (EN)
uv run python scripts/generate_word_papers.py

# 4. Run full verification & invariant audit (Rust + Pytest + 19 Audit Checks)
uv run pytest -v
uv run axiom audit

# 5. Launch real data-backed AXIOM Observatory web UI (http://127.0.0.1:8765)
uv run axiom observatory
```

## Phase II Highlights (`v0.2.0`)

- **Real Radio Astronomy ABAC Campaign (`EXP-010`, `018`, `019`, `020`):** Scanned `3,774,880` fine GBT channels across 4 real scans (`ON1`, `OFF1`, `ON2`, `OFF2`, `202.55 MB`). Blindly confirmed `Voyager 1` (`AX-RF-000001`, `1010`, `SNR 558.3`, `-237.49 Hz` ON1→ON2 shift), rejected 48 intermittent `OFF-1` zero-drift birdies, and reported **0 unresolved extraterrestrial candidates**.
- **Honest Phase I Audit (`EXP-013`, `022`, `024`):** Replaced saturated `ROC-AUC = 1.000` benchmarks with strict cross-scan low-SNR injection-recovery curves (`OFF1→OFF2→ON2`, Unsup `AUC = 0.714`, Calibrated Triage `AUC = 0.800`, `0.00 FA/hr`) and 60 hard abiotic photolysis/volcanic false-positive worlds (exposing naive Gibbs failure at `AUC = 0.556` vs photochemical context `0.9986`).
- **3-Detector `GW170814` & NOAA SWPC (`EXP-009`, `023`):** Verified causal propagation across `H1`/`L1`/`V1` (`H1-L1 = 8.06 ms`), and documented an honest zero-lag null (`r = 0.037`, `p = 0.896`) on real GOES-18 X-rays vs Kp.
- **Autonomous Discovery (`AXIOM Discovery`, `EXP-006..008`):** Blind SINDy nonlinear coupled equation recovery ($R^2 = 0.999988$, `0.0` at $\varepsilon=0$), bidirectional BPSK portal channel (`0.190 bits/sim-s`), and evolutionary optimization with tachyonic rejection.
- **Ecosystem Integration & 5 Real Bug Fixes:** Audited adapters for `omnisky-miner` (`30b7eda5`) and `AstroControlSim` (`994787d4`), eliminating random dummy CNN weights, fallback coordinates, fake IPFS CIDs, synthetic sine-wave audio, and partial TCP 86-byte framing.
- **Reports & Professional Word Papers:** 7 Markdown reports under `reports/` plus publication-grade `.docx` documents in `reports/word/` (`AXIOM_Phase_II_Informe_Cientifico_ES.docx` and `AXIOM_Phase_II_Research_Paper_EN.docx`).
