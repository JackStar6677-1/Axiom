# Graph Report - Axiom  (2026-12-07)

## Corpus Check
- 197 files · ~418,825 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: .npy 9, (none) 2, .parquet 2)

## Summary
- 1063 nodes · 2155 edges · 95 communities (76 shown, 19 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 113 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4ebe5002`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.rs
- json
- nexus.rs
- PROJECT AXIOM — Scientific Foundations & Bibliography (`SCIENTIFIC_FOUNDATIONS.md`)
- find_repo_root
- atlas.py
- run_phase3_campaign.py
- solve_abiotic_equilibrium
- cortex.py
- omnisky_adapter.py
- ligo_gw150914_h1
- ligo_gw150914_l1
- lofar_road_zenodo_meta
- nasa_exoplanets_k218b
- nasa_exoplanets_pscomppars
- nasa_exoplanets_transitspec
- voyager1_gbt_2020
- unreachable_sources
- axiom-engine
- axiom-framework
- export_phase3_desktop_library.py
- AsyncAstroControlClient
- EvidenceOrigin
- spectrum.rs
- explain.py
- SINDyEquationDiscoverer
- AuditedIPFSBackup
- matplotlib_pyplot
- test_phase2_ecosystem_and_discovery.py
- continuum.rs
- AuditedObservationBridge
- run_exp_021_astrocontrol_interferometry
- HYPOTHESES.md
- datasets
- gbt_abac_off1_0012
- gbt_abac_off2_0014
- gbt_abac_on2_0013
- gbt_hires_off1_0012
- gbt_hires_on1_0011
- ligo_gw170814_h1
- ligo_gw170814_l1
- noaa_f107_solar_flux
- noaa_goes_xrays_7d
- noaa_planetary_kp
- Commands
- genesis.rs
- AXIOM Scientific Candidate Report — `AX-RF-000001`
- AXIOM Scientific Candidate Report — `AX-RF-000002`
- AXIOM Scientific Candidate Report — `AX-RF-000003`
- AXIOM Scientific Candidate Report — `AX-RF-000004`
- AXIOM Scientific Candidate Report — `AX-RF-000005`
- AXIOM Scientific Candidate Report — `AX-RF-000006`
- AXIOM Scientific Candidate Report — `AX-RF-000007`
- AXIOM Scientific Candidate Report — `AX-RF-000008`
- AXIOM Scientific Candidate Report — `AX-RF-000009`
- PROJECT AXIOM — Permanent Agent & Scientific Governance (`AGENTS.md`)
- Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`)
- PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)
- CURIOUS_OBSERVATIONS.md
- numpy
- auditory_lab.py
- matplotlib_pyplot
- typing
- unknown_signals.py
- run_gray_scott_morphogenesis
- observatory.py
- run_exp_023_noaa_solar_correlation
- daemon.py
- load_ligo_strain
- phase2_science.py
- phase3_audit.py
- main
- gbt_abacad_off3_0016
- gbt_abacad_on3_0015
- ligo_gw170817_h1
- ligo_gw170817_l1
- ligo_gw190521_h1
- ligo_gw190521_l1
- mast_kepler_tabby_q16
- noaa_rtsw_mag_1m
- noaa_rtsw_wind_1m
- virgo_gw170817_v1
- virgo_gw190521_v1
- run_exp_008_discovery_evolutionary

## God Nodes (most connected - your core abstractions)
1. `find_repo_root()` - 37 edges
2. `data_dir()` - 30 edges
3. `datasets` - 30 edges
4. `EvidenceOrigin` - 22 edges
5. `run_exp_010_018_019_020_real_gbt_abac()` - 22 edges
6. `main()` - 21 edges
7. `run_exp_022_024_heldout_sensitivity_and_blind_eval()` - 20 edges
8. `build_auditory_library()` - 18 edges
9. `load_gbt_waterfall_slice()` - 17 edges
10. `stream_download()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `Phase I & Phase II Status (`v0.2.0 — JackStar Observatory Ecosystem`)` --references--> `AuditedTriageModel`  [INFERRED]
  PROGRESS.md → python/axiom/ecosystem/omnisky_adapter.py
- `3. Apéndice Técnico B — Correcciones de Integridad en el Ecosistema` --references--> `AsyncAstroControlClient`  [INFERRED]
  reports/SCIENTIFIC_DISCOVERY_REPORT.md → python/axiom/ecosystem/astrocontrol_adapter.py
- `Next Research Targets & Operational Roadmap (`NEXT_RESEARCH_TARGETS.md`)` --references--> `SINDyEquationDiscoverer`  [INFERRED]
  reports/NEXT_RESEARCH_TARGETS.md → python/axiom/discovery.py
- `3. Apéndice Técnico B — Correcciones de Integridad en el Ecosistema` --references--> `AuditedObservationBridge`  [INFERRED]
  reports/SCIENTIFIC_DISCOVERY_REPORT.md → python/axiom/ecosystem/omnisky_adapter.py
- `2. The Eight Interoperable Modules` --references--> `BlindPhysicistAgent`  [INFERRED]
  AXIOM_MASTER_PLAN.md → python/axiom/cortex.py

## Import Cycles
- None detected.

## Communities (95 total, 19 thin omitted)

### Community 0 - "main.rs"
Cohesion: 0.10
Nodes (5): DedriftMeta, main(), read_f32_bin(), read_f64_bin(), write_json()

### Community 2 - "nexus.rs"
Cohesion: 0.20
Nodes (7): compute_mutual_information_bits(), compute_transfer_entropy_bits(), NexusConfig, NexusResult, quantize_series(), run_nexus(), test_nexus_joint_energy_conservation_and_information_flow()

### Community 3 - "PROJECT AXIOM — Scientific Foundations & Bibliography (`SCIENTIFIC_FOUNDATIONS.md`)"
Cohesion: 0.25
Nodes (7): 1. Agnostic Signal Detection & Radio Astronomy, 2. Agnostic Thermodynamic Biosignatures, 3. Coupled Hidden-Sector Physics & Transfer Entropy, 4. Open Quantum Systems, Dark Photons, and Traversable Wormhole Channels, 5. Relativistic Geodesics & Null Energy Condition (NEC), 6. Key Peer-Reviewed & Open-Science References, PROJECT AXIOM — Scientific Foundations & Bibliography (`SCIENTIFIC_FOUNDATIONS.md`)

### Community 4 - "find_repo_root"
Cohesion: 0.24
Nodes (11): find_axiom_cli(), find_repo_root(), cmd_audit(), cmd_fetch_data(), cmd_observatory(), cmd_run_experiments(), cmd_run_phase2(), cmd_status() (+3 more)

### Community 5 - "atlas.py"
Cohesion: 0.15
Nodes (24): compute_sha256(), _current_raw_cache_mb(), data_dir(), fetch_all_datasets(), fetch_gbt_abac_cadence(), fetch_ligo_gw150914(), fetch_ligo_virgo_gw170814(), fetch_nasa_exoplanets() (+16 more)

### Community 6 - "run_phase3_campaign.py"
Cohesion: 0.13
Nodes (15): _kron_list(), _partial_trace(), simulate_dark_photon_portal(), simulate_double_slit_complementarity(), simulate_gjw_wormhole_channel(), build_side_hamiltonian(), _single_qubit_op(), solve_lindblad() (+7 more)

### Community 7 - "solve_abiotic_equilibrium"
Cohesion: 0.09
Nodes (11): gibbs_free_energy_kj(), solve_abiotic_equilibrium(), obj(), run_exp_044_045_independent_bios_and_observers(), _simulate_independent_atmosphere_ode(), bootstrap_ci(), run_exp_009_gw170814_3detector(), run_exp_011_multidim_transfer() (+3 more)

### Community 8 - "cortex.py"
Cohesion: 0.07
Nodes (19): 1. System Architecture, 2. The Eight Interoperable Modules, 3. Tensor & Data Representation, 4. Long-Term Roadmap, 5. Phase II Ecosystem Additions (`JackStar Observatory — Powered by AXIOM`), PROJECT AXIOM — Master Architecture Plan (`AXIOM_MASTER_PLAN.md`), EXP-001 — Real GBT Voyager 1 Recovery & Blind SETI Benchmark (`results/exp_001_voyager_and_blind_seti.json`), EXP-002 — Observer-Bias vs. Agnostic Thermodynamic Biosignatures (`results/exp_002_agnostic_biosignatures.json`) (+11 more)

### Community 9 - "omnisky_adapter.py"
Cohesion: 0.10
Nodes (6): Phase I & Phase II Status (`v0.2.0 — JackStar Observatory Ecosystem`), Phase III (EVENT HORIZON — `v0.3.0`) Complete Deliverables, PROJECT AXIOM — Implementation Progress (`PROGRESS.md`), AuditedTriageModel, ModelNotTrainedError, TriageModelMetadata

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
Cohesion: 0.22
Nodes (9): datasets, voyager1_gbt_2020, cached, downloaded_utc, key, local_path, sha256, size_bytes (+1 more)

### Community 17 - "unreachable_sources"
Cohesion: 0.05
Nodes (40): checked_utc, error, reachable, url, checked_utc, error, reachable, url (+32 more)

### Community 22 - "export_phase3_desktop_library.py"
Cohesion: 0.12
Nodes (22): _add_fig(), _add_page_number_footer(), _add_table(), build_experiment_status_csv(), _extract_code_excerpts(), get_real_windows_desktop(), main(), _new_doc() (+14 more)

### Community 23 - "AsyncAstroControlClient"
Cohesion: 0.13
Nodes (12): AntennaPacket, AstroControlProtocol, AsyncAstroControlClient, PacketType, main(), run_server(), VirtualArrayServer, run_live_tcp_roundtrip() (+4 more)

### Community 24 - "EvidenceOrigin"
Cohesion: 0.27
Nodes (4): 4. Phase II Resumption & Observatory Commands, EvidenceOrigin, InvestigationStatus, ⚖️ Epistemic Governance

### Community 25 - "spectrum.rs"
Cohesion: 0.22
Nodes (11): compute_psd_and_metrics(), dedrift_search(), DedriftHit, DedriftOutput, iq_modulate_demodulate(), IqTestResult, median_in_place(), PsdResult (+3 more)

### Community 26 - "explain.py"
Cohesion: 0.19
Nodes (5): crossmatch_frequency_and_sky(), evaluate_radio_candidate_hypotheses(), look_elsewhere_p_value(), write_evidence_bundle(), test_explain_look_elsewhere_and_hypotheses()

### Community 27 - "SINDyEquationDiscoverer"
Cohesion: 0.18
Nodes (4): SINDyEquationDiscoverer, run_exp_006_blind_sindy(), Next Research Targets & Operational Roadmap (`NEXT_RESEARCH_TARGETS.md`), test_sindy_blind_discovery_and_null_control()

### Community 28 - "AuditedIPFSBackup"
Cohesion: 0.16
Nodes (8): AuditedIPFSBackup, BackupResult, 1. Resumen Ejecutivo para el Investigador (Lenguaje Accesible), 2. Apéndice Técnico A — Volumen de Datos Reales Procesados, 3. Apéndice Técnico B — Correcciones de Integridad en el Ecosistema, PROJECT AXIOM — FASE II: Informe de Descubrimiento Científico y Auditoría Empírica, ¿Qué descubrimos realmente — sin inflar métricas ni inventar hallazgos?, test_bugfix3_ipfs_backup_never_fabricates_mock_cid()

### Community 29 - "matplotlib_pyplot"
Cohesion: 0.56
Nodes (6): main(), run_exp_001(), run_exp_002(), run_exp_003(), run_exp_004(), run_exp_005()

### Community 30 - "test_phase2_ecosystem_and_discovery.py"
Cohesion: 0.22
Nodes (4): JackStarEvent, test_bugfix1_untrained_triage_refuses_dummy_weights(), test_event_contract_blocks_simulated_instrument_as_real_obs(), test_observatory_server_endpoints_and_traversal_guard()

### Community 31 - "continuum.rs"
Cohesion: 0.31
Nodes (12): ContinuumConfig, ContinuumResult, geodesic_rhs(), metric_components(), MetricKind, Minkowski, MorrisThorne, Schwarzschild (+4 more)

### Community 32 - "AuditedObservationBridge"
Cohesion: 0.29
Nodes (3): AuditedObservationBridge, CoordinateValidationError, test_bugfix2_observation_bridge_rejects_missing_or_below_horizon_coords()

### Community 34 - "HYPOTHESES.md"
Cohesion: 0.20
Nodes (7): Phase II Audited Hypotheses (`H-P2-1` to `H-P2-8`), PROJECT AXIOM — Hypotheses Registry (`HYPOTHESES.md`), Summary Table, Hypothesis Evaluation Report (`HYPOTHESIS_EVALUATION.md`), 1. Empirical Negative Results on Real Data, 2. Methodological & Simulation Negative Results, Negative Results, Refutations & Discarded Configurations (`NEGATIVE_RESULTS.md`)

### Community 35 - "datasets"
Cohesion: 0.25
Nodes (8): virgo_gw170814_v1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 36 - "gbt_abac_off1_0012"
Cohesion: 0.25
Nodes (8): gbt_abac_off1_0012, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 37 - "gbt_abac_off2_0014"
Cohesion: 0.25
Nodes (8): gbt_abac_off2_0014, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 38 - "gbt_abac_on2_0013"
Cohesion: 0.25
Nodes (8): gbt_abac_on2_0013, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 39 - "gbt_hires_off1_0012"
Cohesion: 0.25
Nodes (8): gbt_hires_off1_0012, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 40 - "gbt_hires_on1_0011"
Cohesion: 0.25
Nodes (8): gbt_hires_on1_0011, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 41 - "ligo_gw170814_h1"
Cohesion: 0.25
Nodes (8): ligo_gw170814_h1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 42 - "ligo_gw170814_l1"
Cohesion: 0.25
Nodes (8): ligo_gw170814_l1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 43 - "noaa_f107_solar_flux"
Cohesion: 0.25
Nodes (8): noaa_f107_solar_flux, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 44 - "noaa_goes_xrays_7d"
Cohesion: 0.25
Nodes (8): noaa_goes_xrays_7d, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 45 - "noaa_planetary_kp"
Cohesion: 0.25
Nodes (8): noaa_planetary_kp, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 46 - "Commands"
Cohesion: 0.25
Nodes (8): Cli, Commands, ContinuumAudit, Dedrift, GenesisRun, IqCheck, NexusRun, Psd

### Community 47 - "genesis.rs"
Cohesion: 0.43
Nodes (4): GenesisConfig, GenesisResult, run_genesis(), test_klein_gordon_symplectic_energy_and_light_cone()

### Community 48 - "AXIOM Scientific Candidate Report — `AX-RF-000001`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000001`, Competing Hypotheses Summary, Leading Hypothesis

### Community 49 - "AXIOM Scientific Candidate Report — `AX-RF-000002`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000002`, Competing Hypotheses Summary, Leading Hypothesis

### Community 50 - "AXIOM Scientific Candidate Report — `AX-RF-000003`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000003`, Competing Hypotheses Summary, Leading Hypothesis

### Community 51 - "AXIOM Scientific Candidate Report — `AX-RF-000004`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000004`, Competing Hypotheses Summary, Leading Hypothesis

### Community 52 - "AXIOM Scientific Candidate Report — `AX-RF-000005`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000005`, Competing Hypotheses Summary, Leading Hypothesis

### Community 53 - "AXIOM Scientific Candidate Report — `AX-RF-000006`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000006`, Competing Hypotheses Summary, Leading Hypothesis

### Community 54 - "AXIOM Scientific Candidate Report — `AX-RF-000007`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000007`, Competing Hypotheses Summary, Leading Hypothesis

### Community 55 - "AXIOM Scientific Candidate Report — `AX-RF-000008`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000008`, Competing Hypotheses Summary, Leading Hypothesis

### Community 56 - "AXIOM Scientific Candidate Report — `AX-RF-000009`"
Cohesion: 0.50
Nodes (3): AXIOM Scientific Candidate Report — `AX-RF-000009`, Competing Hypotheses Summary, Leading Hypothesis

### Community 57 - "PROJECT AXIOM — Permanent Agent & Scientific Governance (`AGENTS.md`)"
Cohesion: 0.40
Nodes (4): 1. Multidisciplinary Team Roles, 2. Non-Negotiable Scientific & Engineering Rules, 3. Resumption Checklist for Any New Agent, PROJECT AXIOM — Permanent Agent & Scientific Governance (`AGENTS.md`)

### Community 58 - "Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`)"
Cohesion: 0.50
Nodes (3): Non-Electromagnetic Real Event Verification, Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`), Unresolved Priority Candidates Count

### Community 59 - "PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)"
Cohesion: 0.50
Nodes (3): Phase I + Phase II Programmatic Audit (`uv run axiom audit` — 19/19 Checks), Phase III (EVENT HORIZON) Additional Programmatic Audit Checks (26/26 Total), PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)

### Community 61 - "numpy"
Cohesion: 0.12
Nodes (11): load_gbt_waterfall_slice(), run_exp_022_024_heldout_sensitivity_and_blind_eval(), load_clean_windows(), condition_gbt_bandpass(), inject_synthetic_signal(), whiten_and_bandpass_gw(), run_exp_050_reserved_scan_discovery_and_paired_stats(), load_wins() (+3 more)

### Community 62 - "auditory_lab.py"
Cohesion: 0.21
Nodes (10): _bandpass_audio(), build_auditory_library(), _export_wav_and_mp3(), _normalize_pcm16(), _resample_speed(), _save_audio_spectrogram(), _spectral_gate_denoise(), _timeseries_to_audio_pitch() (+2 more)

### Community 63 - "matplotlib_pyplot"
Cohesion: 0.16
Nodes (8): crc8(), hamming74_decode(), hamming74_encode(), run_exp_035_036_037_nexus_ssh(), run_protocol_trial(), _simulate_fdm_coupled_burst(), integrate(), test_hamming74_single_bit_correction_and_crc8()

### Community 64 - "typing"
Cohesion: 0.14
Nodes (4): verify_genesis_physics(), run_portal_phase_diagram_and_bridge(), test_genesis_klein_gordon_invariants(), test_nexus_energy_conservation_and_resonant_bridge()

### Community 65 - "unknown_signals.py"
Cohesion: 0.15
Nodes (6): run_exp_010_018_019_020_real_gbt_abac(), analyze_unknown_signal(), lempel_ziv_complexity(), run_exp_029_030_033_unknown_signals_and_ood(), run_exp_031_cross_observatory_lagged_spaceweather(), zlib_compressibility_ratio()

### Community 66 - "run_gray_scott_morphogenesis"
Cohesion: 0.17
Nodes (6): evaluate_three_observers(), generate_planetary_benchmark(), add_world(), run_gray_scott_morphogenesis(), test_gray_scott_self_organization(), test_observer_bias_vs_agnostic_benchmark()

### Community 67 - "observatory.py"
Cohesion: 0.15
Nodes (4): build_observatory_snapshot(), make_handler(), do_GET(), _send_json()

### Community 69 - "daemon.py"
Cohesion: 0.13
Nodes (5): collect_hardware_telemetry(), PersistentJobQueue, run_exp_012_chemical_networks(), audit_phase1_and_external_repos(), main()

### Community 71 - "phase2_science.py"
Cohesion: 0.16
Nodes (13): _run_cli(), run_continuum(), run_dedrift(), run_genesis(), run_iq_check(), run_nexus(), run_psd(), run_continuum_suite() (+5 more)

### Community 72 - "phase3_audit.py"
Cohesion: 0.11
Nodes (11): load_ligo_strain(), analyze_real_gw170817_and_gw190521(), analyze_real_tabbys_star_kepler(), run_exp_028_historical_lab(), run_historical_reconstructions(), _chirp_template(), compute_paired_bootstrap_and_poisson_audit(), _matched_filter_complex() (+3 more)

### Community 73 - "main"
Cohesion: 0.17
Nodes (4): InternalScientificCommittee, run_exp_038_partial_observability_limits(), save_phenomena_registry(), main()

### Community 77 - "gbt_abacad_off3_0016"
Cohesion: 0.25
Nodes (8): gbt_abacad_off3_0016, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 78 - "gbt_abacad_on3_0015"
Cohesion: 0.25
Nodes (8): gbt_abacad_on3_0015, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 79 - "ligo_gw170817_h1"
Cohesion: 0.25
Nodes (8): ligo_gw170817_h1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 80 - "ligo_gw170817_l1"
Cohesion: 0.25
Nodes (8): ligo_gw170817_l1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 81 - "ligo_gw190521_h1"
Cohesion: 0.25
Nodes (8): ligo_gw190521_h1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 82 - "ligo_gw190521_l1"
Cohesion: 0.25
Nodes (8): ligo_gw190521_l1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 83 - "mast_kepler_tabby_q16"
Cohesion: 0.25
Nodes (8): mast_kepler_tabby_q16, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 84 - "noaa_rtsw_mag_1m"
Cohesion: 0.25
Nodes (8): noaa_rtsw_mag_1m, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 85 - "noaa_rtsw_wind_1m"
Cohesion: 0.25
Nodes (8): noaa_rtsw_wind_1m, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 86 - "virgo_gw170817_v1"
Cohesion: 0.25
Nodes (8): virgo_gw170817_v1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

### Community 87 - "virgo_gw190521_v1"
Cohesion: 0.25
Nodes (8): virgo_gw190521_v1, cached, downloaded_utc, key, local_path, sha256, size_bytes, url

## Knowledge Gaps
- **11 isolated node(s):** `axiom-framework`, `axiom-engine`, `Minkowski`, `MorrisThorne`, `Schwarzschild` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 558 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `datasets` connect `voyager1_gbt_2020` to `ligo_gw150914_h1`, `ligo_gw150914_l1`, `lofar_road_zenodo_meta`, `nasa_exoplanets_k218b`, `nasa_exoplanets_pscomppars`, `nasa_exoplanets_transitspec`, `unreachable_sources`, `datasets`, `gbt_abac_off1_0012`, `gbt_abac_off2_0014`, `gbt_abac_on2_0013`, `gbt_hires_off1_0012`, `gbt_hires_on1_0011`, `ligo_gw170814_h1`, `ligo_gw170814_l1`, `noaa_f107_solar_flux`, `noaa_goes_xrays_7d`, `noaa_planetary_kp`, `gbt_abacad_off3_0016`, `gbt_abacad_on3_0015`, `ligo_gw170817_h1`, `ligo_gw170817_l1`, `ligo_gw190521_h1`, `ligo_gw190521_l1`, `mast_kepler_tabby_q16`, `noaa_rtsw_mag_1m`, `noaa_rtsw_wind_1m`, `virgo_gw170817_v1`, `virgo_gw190521_v1`?**
  _High betweenness centrality (0.288) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `find_repo_root()` (e.g. with `main()` and `main()`) actually correct?**
  _`find_repo_root()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `axiom-framework`, `axiom-engine`, `Minkowski` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `main.rs` be split into smaller, more focused modules?**
  _Cohesion score 0.1038961038961039 - nodes in this community are weakly interconnected._
- **Why does `⚖️ Epistemic Governance` connect `EvidenceOrigin` to `unreachable_sources`?**
  _High betweenness centrality (0.274) - this node is a cross-community bridge._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `EvidenceOrigin` connect `EvidenceOrigin` to `unknown_signals.py`, `run_exp_023_noaa_solar_correlation`, `run_exp_008_discovery_evolutionary`, `daemon.py`, `solve_abiotic_equilibrium`, `phase2_science.py`, `explain.py`, `SINDyEquationDiscoverer`, `numpy`, `test_phase2_ecosystem_and_discovery.py`?**
  _High betweenness centrality (0.188) - this node is a cross-community bridge._