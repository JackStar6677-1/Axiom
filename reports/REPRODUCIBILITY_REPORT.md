# Reproducibility Report (`REPRODUCIBILITY_REPORT.md`)

## 1. Environment & Pinned Versions

- **Host OS:** Windows 11 (`x86_64-pc-windows-msvc`)
- **CPU / RAM:** Intel Core i7-11370H (4 physical / 8 logical cores), 15.79 GB RAM
- **Rust Toolchain:** `rustc 1.100.0`, `cargo 1.100.0` (`CARGO_BUILD_JOBS=4`, pure-Rust release binary `rust/target/release/axiom-cli.exe`)
- **Python Environment:** `Python 3.13.17` managed via `uv 0.13.9` (`pyproject.toml` + `uv.lock`)
- **Deterministic Random Seed:** `20261207` across all stochastic benchmarks (`EXP-001`..`EXP-024`)
- **Pinned Ecosystem Repositories (`ecosystem/ecosystem_manifest.json`):**
  - `omnisky-miner`: `30b7eda50146be258777e4f923ebd54a0f67adb9` (remote unmodified)
  - `AstroControlSim`: `994787d4cd9064b10d573ffd5410bd262103f6bf` (remote unmodified)

## 2. Exact End-to-End Reproduction Commands (PowerShell)

```powershell
# 1. Build & test Rust high-performance engine
$env:CARGO_BUILD_JOBS = "4"
Push-Location rust ; cargo test --release ; cargo build --release ; Pop-Location

# 2. Fetch all public real datasets with SHA-256 verification
uv run axiom fetch-data

# 3. Execute Phase I baseline suite (EXP-001..EXP-005)
uv run axiom run-experiments

# 4. Execute Phase II real-data discovery & audit campaign (EXP-006..EXP-024)
uv run axiom run-phase2

# 5. Generate Word (.docx) scientific report (ES) & research paper (EN)
uv run python scripts/generate_word_papers.py

# 6. Run full regression & invariant verification suite
uv run pytest -v
uv run axiom audit

# 7. Launch local real-data AXIOM Observatory UI (http://127.0.0.1:8765)
uv run axiom observatory
```

## 3. Data Provenance Checksums

All 15 tracked public datasets are hashed with SHA-256 in `data/manifest.json` and programmatically checked by `tests/test_atlas_and_spectrum.py::test_manifest_sha256_integrity_if_present`.
