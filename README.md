# PROJECT AXIOM

**Computational Research of Information, Hidden Interactions, and Spacetime**

> *Do not break the laws of reality. Discover the laws we have yet to understand.*

PROJECT AXIOM is an 8-module hybrid **Rust + Python** scientific research framework built to investigate how information is detected, reconstructed, and transmitted across known and hypothetical physical systems—grounded in real public astronomical datasets, strict conservation laws, and observer-agnostic machine learning.

## Quickstart

```powershell
# 1. Build & test the high-performance Rust engine
$env:CARGO_BUILD_JOBS = "4"
Push-Location rust ; cargo test --release ; cargo build --release ; Pop-Location

# 2. Check repository & dataset status
uv run axiom status

# 3. Fetch public scientific datasets & execute all 5 experiments
uv run axiom fetch-data
uv run axiom run-experiments

# 4. Run full automated verification & invariant audit
uv run pytest -v
uv run axiom audit
```

## Headline Verified Results (`v0.1.0`)

- **Real Radio Astronomy (`EXP-001`):** Blindly recovered `VOYAGER-1` in Breakthrough Listen GBT data at `8419.5427 MHz` (`SNR = 584.40`, drift `-0.375 Hz/s`), and achieved **`1.000` ROC-AUC** on blind multi-family injections over real GBT noise (outperforming linear de-drifting on chirped bursts, `1.00` vs `0.80` recall).
- **Observer-Bias & Agnostic Biosignatures (`EXP-002`):** Across 160 planetary atmospheres + `501` NASA Exoplanet Archive records (including `K2-18 b`), an $\text{O}_2$-phobic alien observer scored **`0.00` recall on Modern Earth**, whereas `AXIOM Bios` thermodynamic Gibbs disequilibrium achieved **`1.000` ROC-AUC** across oxic, anoxic, and cryogenic alien worlds.
- **Gravitational Waves (`EXP-003`):** Recovered the `GW150914` Hanford/Livingston cross-correlation peak (`r = 0.4705`) at `7.32 ms`, strictly inside the `±10.01 ms` speed-of-light chord bound.
- **Hidden-Sector Portal & Resonant Bridge (`EXP-004`):** Conserved joint two-sector Hamiltonian energy to `2.87e-5`, detected hidden coupling blindly (`ROC-AUC = 1.000`), and achieved a `6.74x` resonant normal-mode amplification.
- **Quantum & Relativistic Audits (`EXP-005`):** Verified Lindblad $V^2 + D^2 \le 1$, dark-photon kinetic mixing (`< 1e-4` error), 8-qubit GJW wormhole causality ($I=0$ at $g=0$), Schwarzschild GR deflection (`0.304%` max error), and Morris-Thorne NEC exotic-matter violation (`nec_violated = True`).

## Governance & Scientific Documentation

- [AGENTS.md](AGENTS.md) — Multidisciplinary roles, anti-hardcoding rules, and resumption checklist
- [AXIOM_MASTER_PLAN.md](AXIOM_MASTER_PLAN.md) — Architecture, 8-module design, and roadmap
- [SCIENTIFIC_FOUNDATIONS.md](SCIENTIFIC_FOUNDATIONS.md) — Equations and peer-reviewed bibliography
- [HYPOTHESES.md](HYPOTHESES.md) — Tier 1, Tier 2, and excluded Tier 3 hypotheses
- [DATASETS.md](DATASETS.md) — Public data sources, sizes, and SHA-256 provenance
- [EXPERIMENTS.md](EXPERIMENTS.md) — Full experimental methodology and measured results
- [PROGRESS.md](PROGRESS.md) — Module implementation status and next phases
- [VALIDATION.md](VALIDATION.md) — Mathematical & physical invariant audit ledger
