# Graph Report - Axiom  (2026-12-07)

## Corpus Check
- 43 files · ~61,911 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: .parquet 2, (none) 1, .lock 1)

## Summary
- 363 nodes · 696 edges · 22 communities (17 shown, 5 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 17 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `740b9cca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.rs
- run_all_experiments.py
- nexus.rs
- README.md
- bridge.py
- atlas.py
- numpy
- bios.py
- cortex.py
- BlindPhysicistAgent
- ligo_gw150914_h1
- ligo_gw150914_l1
- lofar_road_zenodo_meta
- nasa_exoplanets_k218b
- nasa_exoplanets_pscomppars
- nasa_exoplanets_transitspec
- voyager1_gbt_2020
- datasets
- axiom-engine
- axiom-framework

## God Nodes (most connected - your core abstractions)
1. `run_exp_001()` - 15 edges
2. `stream_download()` - 13 edges
3. `find_repo_root()` - 13 edges
4. `run_exp_002()` - 12 edges
5. `run_dedrift()` - 11 edges
6. `run_exp_005()` - 11 edges
7. `simulate_gjw_wormhole_channel()` - 10 edges
8. `main()` - 10 edges
9. `run_exp_003()` - 10 edges
10. `data_dir()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `EXP-001 — Real GBT Voyager 1 Recovery & Blind SETI Benchmark (`results/exp_001_voyager_and_blind_seti.json`)` --references--> `AgnosticAnomalyEnsemble`  [INFERRED]
  EXPERIMENTS.md → python/axiom/cortex.py
- `2. The Eight Interoperable Modules` --references--> `BlindPhysicistAgent`  [INFERRED]
  AXIOM_MASTER_PLAN.md → python/axiom/cortex.py
- `Next Research Phases` --references--> `BlindPhysicistAgent`  [INFERRED]
  PROGRESS.md → python/axiom/cortex.py
- `test_manifest_sha256_integrity_if_present()` --calls--> `compute_sha256()`  [EXTRACTED]
  tests/test_atlas_and_spectrum.py → python/axiom/atlas.py
- `run_exp_001()` --uses--> `AgnosticFeatureExtractor`  [INFERRED]
  scripts/run_all_experiments.py → python/axiom/cortex.py

## Import Cycles
- None detected.

## Communities (22 total, 5 thin omitted)

### Community 0 - "main.rs"
Cohesion: 0.06
Nodes (24): Cli, Commands, ContinuumAudit, Dedrift, GenesisRun, IqCheck, NexusRun, Psd (+16 more)

### Community 1 - "run_all_experiments.py"
Cohesion: 0.09
Nodes (14): run_continuum_suite(), verify_genesis_physics(), condition_gbt_bandpass(), whiten_and_bandpass_gw(), main(), run_exp_001(), run_exp_002(), run_exp_003() (+6 more)

### Community 2 - "nexus.rs"
Cohesion: 0.10
Nodes (23): ContinuumConfig, ContinuumResult, geodesic_rhs(), metric_components(), MetricKind, Minkowski, MorrisThorne, Schwarzschild (+15 more)

### Community 3 - "README.md"
Cohesion: 0.06
Nodes (26): 1. Multidisciplinary Team Roles, 2. Non-Negotiable Scientific & Engineering Rules, 3. Resumption Checklist for Any New Agent, PROJECT AXIOM — Permanent Agent & Scientific Governance (`AGENTS.md`), PROJECT AXIOM — Scientific Datasets & Provenance (`DATASETS.md`), Remote Streaming Strategy, Tracked Public Datasets (`data/manifest.json`), EXP-002 — Observer-Bias vs. Agnostic Thermodynamic Biosignatures (`results/exp_002_agnostic_biosignatures.json`) (+18 more)

### Community 4 - "bridge.py"
Cohesion: 0.17
Nodes (17): find_axiom_cli(), find_repo_root(), _run_cli(), run_continuum(), run_dedrift(), run_genesis(), run_iq_check(), run_nexus() (+9 more)

### Community 5 - "atlas.py"
Cohesion: 0.20
Nodes (14): compute_sha256(), _current_raw_cache_mb(), data_dir(), fetch_all_datasets(), fetch_ligo_gw150914(), fetch_nasa_exoplanets(), fetch_voyager1_gbt(), inspect_lofar_road_zenodo() (+6 more)

### Community 6 - "numpy"
Cohesion: 0.17
Nodes (14): _kron_list(), _partial_trace(), simulate_dark_photon_portal(), simulate_double_slit_complementarity(), simulate_gjw_wormhole_channel(), build_side_hamiltonian(), _single_qubit_op(), solve_lindblad() (+6 more)

### Community 7 - "bios.py"
Cohesion: 0.12
Nodes (10): evaluate_three_observers(), generate_planetary_benchmark(), add_world(), gibbs_free_energy_kj(), run_gray_scott_morphogenesis(), solve_abiotic_equilibrium(), obj(), test_gibbs_minimization_conservation_and_nonnegativity() (+2 more)

### Community 8 - "cortex.py"
Cohesion: 0.13
Nodes (7): EXP-001 — Real GBT Voyager 1 Recovery & Blind SETI Benchmark (`results/exp_001_voyager_and_blind_seti.json`), AgnosticAnomalyEnsemble, AgnosticFeatureExtractor, _gini(), _permutation_entropy(), inject_synthetic_signal(), test_cortex_unsupervised_ensemble_separates_unseen_signal()

### Community 9 - "BlindPhysicistAgent"
Cohesion: 0.12
Nodes (10): 1. System Architecture, 2. The Eight Interoperable Modules, 3. Tensor & Data Representation, 4. Long-Term Roadmap, PROJECT AXIOM — Master Architecture Plan (`AXIOM_MASTER_PLAN.md`), Module & Deliverable Status, Next Research Phases, PROJECT AXIOM — Implementation Progress (`PROGRESS.md`) (+2 more)

### Community 10 - "ligo_gw150914_h1"
Cohesion: 0.25
Nodes (8): ligo_gw150914_h1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 11 - "ligo_gw150914_l1"
Cohesion: 0.25
Nodes (8): ligo_gw150914_l1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 12 - "lofar_road_zenodo_meta"
Cohesion: 0.25
Nodes (8): lofar_road_zenodo_meta, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 13 - "nasa_exoplanets_k218b"
Cohesion: 0.25
Nodes (8): nasa_exoplanets_k218b, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 14 - "nasa_exoplanets_pscomppars"
Cohesion: 0.25
Nodes (8): nasa_exoplanets_pscomppars, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 15 - "nasa_exoplanets_transitspec"
Cohesion: 0.25
Nodes (8): nasa_exoplanets_transitspec, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 16 - "voyager1_gbt_2020"
Cohesion: 0.25
Nodes (8): voyager1_gbt_2020, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

## Knowledge Gaps
- **11 isolated node(s):** `axiom-framework`, `axiom-engine`, `Minkowski`, `Schwarzschild`, `MorrisThorne` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 164 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `BlindPhysicistAgent` connect `BlindPhysicistAgent` to `cortex.py`, `run_all_experiments.py`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `run_exp_001()` (e.g. with `AgnosticAnomalyEnsemble` and `AgnosticFeatureExtractor`) actually correct?**
  _`run_exp_001()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `axiom-framework`, `axiom-engine`, `Minkowski` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `main.rs` be split into smaller, more focused modules?**
  _Cohesion score 0.0595959595959596 - nodes in this community are weakly interconnected._
- **Why does `AgnosticAnomalyEnsemble` connect `cortex.py` to `run_all_experiments.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Should `run_all_experiments.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09230769230769231 - nodes in this community are weakly interconnected._
- **Why does `PROJECT AXIOM — Experimental Log & Measured Results (`EXPERIMENTS.md`)` connect `README.md` to `cortex.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._