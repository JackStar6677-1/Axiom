# PROJECT AXIOM — Agent & Laboratory Operating Rules

## 1. Zero-Waste & Automatic Cleanup Policy (Mandatory)
- Every campaign, experiment, or research task MUST leave the laboratory clean, organized, and documented.
- Run `uv run axiom cleanup --safe` or `uv run axiom maintenance` after heavy runs to clean temporary caches (`__pycache__`, `.pytest_cache`, `build/`, rotated `data/logs/`).
- **Never delete:** source code, configs, scientific results (`results/*.json`, `results/figures/`), anomaly evidence (`evidence/`, `registry/`), **original raw signal/light-curve/spectrum fragments, headers, masks, and metadata required to independently audit top candidates**, selected audio/spectrograms, Word/Markdown reports, or SHA-256 manifests (`data/manifest.json`).
- **Pre-deletion verification:** Before deleting recoverable raw bulk downloads (e.g., full FITS/filterbank archives), log provenance URL, checksum, and reproduction command, and ensure any surviving candidate cutout is preserved first.
- **Never touch:** personal files outside AXIOM, external repositories, credentials, or any external non-AXIOM infrastructure.

## 2. Distributed Computing Policy (`Nova`, `Star`, `Nexus`)
- Use `uv run axiom cluster status` and `axiom.distributed.select_best_node()` to inspect available CPU, RAM, disk, and latency.
- Only authorized SSH aliases (`star`, `nexus`) from `~/.ssh/config` may be queried; never hardcode IPs or credentials in the repository.
- Never interfere with existing services on `star` or `nexus`, and never fabricate remote runs when a node is offline.

## 3. Epistemic Integrity, Strict Contracts & Novelty Levels (`N0`–`N3`)
- Maintain strict separation between `OBSERVATIONAL_REAL`, `REAL_WITH_SYNTHETIC_INJECTION`, `PHYSICAL_SIMULATION`, and `SIMULATED_INSTRUMENT`.
- Never declare physical Doppler drift without passing `check_doppler_resolvability()` (`DOPPLER_RESOLVED`), never substitute `(0,0)` for missing coordinates, and never label composite robust indices as Gaussian sigmas.
- Classify findings using independent novelty levels: `N0` (known phenomenon reproduced), `N1` (new to AXIOM), `N2` (potentially novel candidate with documented bibliographic search), `N3` (independently reproduced on independent data & ready for external peer review — never auto-promoted by score alone).
- Never fabricate detections, anomalies, publications, or synthetic replacements for unreachable APIs.
