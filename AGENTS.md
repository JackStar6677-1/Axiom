# PROJECT AXIOM — Agent & Laboratory Operating Rules

## 1. Zero-Waste & Automatic Cleanup Policy (Mandatory)
- Every campaign, experiment, or research task MUST leave the laboratory clean, organized, and documented.
- Run `uv run axiom cleanup --safe` or `uv run axiom maintenance` after heavy runs to clean temporary caches (`__pycache__`, `.pytest_cache`, `build/`, rotated `data/logs/`).
- **Never delete:** source code, configs, scientific results (`results/*.json`, `results/figures/`), anomaly evidence (`evidence/`, `registry/`), selected audio/spectrograms, Word/Markdown reports, or SHA-256 manifests (`data/manifest.json`).
- **Never touch:** personal files outside AXIOM, external repositories, credentials, or school infrastructure (`ccg-fisico`, `ccg-profe`).

## 2. Distributed Computing Policy (`Nova`, `Star`, `Nexus`)
- Use `uv run axiom cluster status` and `axiom.distributed.select_best_node()` to inspect available CPU, RAM, disk, and latency.
- Only authorized SSH aliases (`star`, `nexus`) from `~/.ssh/config` may be queried; never hardcode IPs or credentials in the repository.
- Never interfere with existing services on `star` or `nexus`.

## 3. Epistemic Integrity
- Maintain strict separation between `REAL_OBSERVATION`, `PHYSICAL_SIMULATION`, and `SIMULATED_INSTRUMENT`.
- Never fabricate detections, anomalies, or synthetic replacements for unreachable APIs.
