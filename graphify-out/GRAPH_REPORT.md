# Graph Report - Axiom  (2026-12-07)

## Corpus Check
- 197 files · ~414,642 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: .npy 9, .parquet 2, (none) 1)

## Summary
- 1050 nodes · 2142 edges · 101 communities (83 shown, 18 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 109 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `68e873ce`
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
- run_exp_022_024_heldout_sensitivity_and_blind_eval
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
- astrocontrol_adapter.py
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
- PROJECT AXIOM — Phase III: EVENT HORIZON (`v0.3.0`)
- Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`)
- PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)
- CURIOUS_OBSERVATIONS.md
- numpy
- auditory_lab.py
- matplotlib_pyplot
- typing
- unknown_signals.py
- bios.py
- observatory.py
- phase2_science.py
- daemon.py
- load_ligo_strain
- bridge.py
- historical_lab.py
- main
- run_exp_025_gw170814_closure_fix
- run_portal_phase_diagram_and_bridge
- test_cortex_and_bios.py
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
- PROJECT AXIOM — Experimental Log & Measured Results (`EXPERIMENTS.md`)
- run_exp_044_045_independent_bios_and_observers
- run_exp_008_discovery_evolutionary
- PROJECT AXIOM — Master Architecture Plan (`AXIOM_MASTER_PLAN.md`)
- PROJECT AXIOM — Implementation Progress (`PROGRESS.md`)
- audit_phase1_and_external_repos

## God Nodes (most connected - your core abstractions)
1. `find_repo_root()` - 37 edges
2. `datasets` - 30 edges
3. `data_dir()` - 30 edges
4. `run_exp_010_018_019_020_real_gbt_abac()` - 22 edges
5. `EvidenceOrigin` - 21 edges
6. `main()` - 21 edges
7. `run_exp_022_024_heldout_sensitivity_and_blind_eval()` - 20 edges
8. `build_auditory_library()` - 18 edges
9. `stream_download()` - 17 edges
10. `load_gbt_waterfall_slice()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `Phase III: EVENT HORIZON Highlights (`v0.3.0`)` --references--> `InternalScientificCommittee`  [INFERRED]
  README.md → python/axiom/beyond.py
- `Phase I & Phase II Status (`v0.2.0 — JackStar Observatory Ecosystem`)` --references--> `AuditedTriageModel`  [INFERRED]
  PROGRESS.md → python/axiom/ecosystem/omnisky_adapter.py
- `EXP-001 — Real GBT Voyager 1 Recovery & Blind SETI Benchmark (`results/exp_001_voyager_and_blind_seti.json`)` --references--> `AgnosticAnomalyEnsemble`  [INFERRED]
  EXPERIMENTS.md → python/axiom/cortex.py
- `3. Apéndice Técnico B — Correcciones de Integridad en el Ecosistema` --references--> `AsyncAstroControlClient`  [INFERRED]
  reports/SCIENTIFIC_DISCOVERY_REPORT.md → python/axiom/ecosystem/astrocontrol_adapter.py
- `4. Phase II Resumption & Observatory Commands` --references--> `EvidenceOrigin`  [INFERRED]
  AGENTS.md → python/axiom/ecosystem/contracts.py

## Import Cycles
- None detected.

## Communities (101 total, 18 thin omitted)

### Community 0 - "main.rs"
Cohesion: 0.10
Nodes (5): DedriftMeta, main(), read_f32_bin(), read_f64_bin(), write_json()

### Community 1 - "json"
Cohesion: 0.10
Nodes (6): main(), run_exp_001(), run_exp_002(), run_exp_004(), run_exp_005(), test_phase3_measured_invariants_and_gw170814_closure()

### Community 2 - "nexus.rs"
Cohesion: 0.20
Nodes (7): compute_mutual_information_bits(), compute_transfer_entropy_bits(), NexusConfig, NexusResult, quantize_series(), run_nexus(), test_nexus_joint_energy_conservation_and_information_flow()

### Community 3 - "PROJECT AXIOM — Scientific Foundations & Bibliography (`SCIENTIFIC_FOUNDATIONS.md`)"
Cohesion: 0.25
Nodes (7): 1. Agnostic Signal Detection & Radio Astronomy, 2. Agnostic Thermodynamic Biosignatures, 3. Coupled Hidden-Sector Physics & Transfer Entropy, 4. Open Quantum Systems, Dark Photons, and Traversable Wormhole Channels, 5. Relativistic Geodesics & Null Energy Condition (NEC), 6. Key Peer-Reviewed & Open-Science References, PROJECT AXIOM — Scientific Foundations & Bibliography (`SCIENTIFIC_FOUNDATIONS.md`)

### Community 4 - "find_repo_root"
Cohesion: 0.20
Nodes (11): find_axiom_cli(), find_repo_root(), cmd_audit(), cmd_fetch_data(), cmd_observatory(), cmd_run_experiments(), cmd_run_phase2(), cmd_status() (+3 more)

### Community 5 - "atlas.py"
Cohesion: 0.13
Nodes (26): compute_sha256(), _current_raw_cache_mb(), data_dir(), fetch_all_datasets(), fetch_gbt_abac_cadence(), fetch_ligo_gw150914(), fetch_ligo_virgo_gw170814(), fetch_nasa_exoplanets() (+18 more)

### Community 6 - "run_phase3_campaign.py"
Cohesion: 0.11
Nodes (15): _kron_list(), _partial_trace(), simulate_dark_photon_portal(), simulate_double_slit_complementarity(), simulate_gjw_wormhole_channel(), build_side_hamiltonian(), _single_qubit_op(), solve_lindblad() (+7 more)

### Community 7 - "run_exp_022_024_heldout_sensitivity_and_blind_eval"
Cohesion: 0.15
Nodes (10): EvidenceOrigin, run_exp_007_bidirectional_channel(), run_exp_011_multidim_transfer(), run_exp_012_chemical_networks(), run_exp_013_hard_abiotic_biosignatures(), run_exp_014_015_016_physics_audits(), run_exp_021_astrocontrol_interferometry(), run_exp_022_024_heldout_sensitivity_and_blind_eval() (+2 more)

### Community 8 - "cortex.py"
Cohesion: 0.19
Nodes (3): AgnosticAnomalyEnsemble, _gini(), _permutation_entropy()

### Community 9 - "omnisky_adapter.py"
Cohesion: 0.13
Nodes (4): AuditedTriageModel, ModelNotTrainedError, TriageModelMetadata, test_bugfix1_untrained_triage_refuses_dummy_weights()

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

### Community 17 - "unreachable_sources"
Cohesion: 0.07
Nodes (25): checked_utc, error, reachable, url, checked_utc, error, reachable, url (+17 more)

### Community 22 - "export_phase3_desktop_library.py"
Cohesion: 0.12
Nodes (22): _add_fig(), _add_page_number_footer(), _add_table(), build_experiment_status_csv(), _extract_code_excerpts(), get_real_windows_desktop(), main(), _new_doc() (+14 more)

### Community 23 - "AsyncAstroControlClient"
Cohesion: 0.19
Nodes (8): AntennaPacket, AstroControlProtocol, AsyncAstroControlClient, run_live_tcp_roundtrip(), handle(), test_bugfix4_astrocontrol_86byte_fragmented_tcp_async(), run_fragmented_loopback(), handle()

### Community 24 - "EvidenceOrigin"
Cohesion: 0.14
Nodes (6): 1. Multidisciplinary Team Roles, 2. Non-Negotiable Scientific & Engineering Rules, 3. Resumption Checklist for Any New Agent, 4. Phase II Resumption & Observatory Commands, PROJECT AXIOM — Permanent Agent & Scientific Governance (`AGENTS.md`), InvestigationStatus

### Community 25 - "spectrum.rs"
Cohesion: 0.22
Nodes (11): compute_psd_and_metrics(), dedrift_search(), DedriftHit, DedriftOutput, iq_modulate_demodulate(), IqTestResult, median_in_place(), PsdResult (+3 more)

### Community 26 - "explain.py"
Cohesion: 0.19
Nodes (6): crossmatch_frequency_and_sky(), evaluate_radio_candidate_hypotheses(), look_elsewhere_p_value(), write_evidence_bundle(), run_exp_010_018_019_020_real_gbt_abac(), test_explain_look_elsewhere_and_hypotheses()

### Community 27 - "SINDyEquationDiscoverer"
Cohesion: 0.20
Nodes (4): SINDyEquationDiscoverer, run_exp_006_blind_sindy(), Next Research Targets & Operational Roadmap (`NEXT_RESEARCH_TARGETS.md`), test_sindy_blind_discovery_and_null_control()

### Community 28 - "AuditedIPFSBackup"
Cohesion: 0.16
Nodes (8): AuditedIPFSBackup, BackupResult, 1. Resumen Ejecutivo para el Investigador (Lenguaje Accesible), 2. Apéndice Técnico A — Volumen de Datos Reales Procesados, 3. Apéndice Técnico B — Correcciones de Integridad en el Ecosistema, PROJECT AXIOM — FASE II: Informe de Descubrimiento Científico y Auditoría Empírica, ¿Qué descubrimos realmente — sin inflar métricas ni inventar hallazgos?, test_bugfix3_ipfs_backup_never_fabricates_mock_cid()

### Community 29 - "astrocontrol_adapter.py"
Cohesion: 0.27
Nodes (4): PacketType, main(), run_server(), VirtualArrayServer

### Community 30 - "test_phase2_ecosystem_and_discovery.py"
Cohesion: 0.21
Nodes (3): JackStarEvent, test_event_contract_blocks_simulated_instrument_as_real_obs(), test_observatory_server_endpoints_and_traversal_guard()

### Community 31 - "continuum.rs"
Cohesion: 0.31
Nodes (12): ContinuumConfig, ContinuumResult, geodesic_rhs(), metric_components(), MetricKind, Minkowski, MorrisThorne, Schwarzschild (+4 more)

### Community 32 - "AuditedObservationBridge"
Cohesion: 0.27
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
Cohesion: 0.22
Nodes (9): datasets, gbt_abac_on2_0013, cached, downloaded_utc, key, local_path, sha256, size_bytes (+1 more)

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

### Community 57 - "PROJECT AXIOM — Phase III: EVENT HORIZON (`v0.3.0`)"
Cohesion: 0.33
Nodes (5): Operational PowerShell Scripts, Phase II Highlights (`v0.2.0`), Phase III: EVENT HORIZON Highlights (`v0.3.0`), PROJECT AXIOM — Phase III: EVENT HORIZON (`v0.3.0`), Quickstart & Unified Launchers

### Community 58 - "Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`)"
Cohesion: 0.50
Nodes (3): Non-Electromagnetic Real Event Verification, Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`), Unresolved Priority Candidates Count

### Community 59 - "PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)"
Cohesion: 0.50
Nodes (3): Phase I + Phase II Programmatic Audit (`uv run axiom audit` — 19/19 Checks), Phase III (EVENT HORIZON) Additional Programmatic Audit Checks (26/26 Total), PROJECT AXIOM — Mathematical, Physical & Integrity Validation Ledger (`VALIDATION.md`)

### Community 61 - "numpy"
Cohesion: 0.15
Nodes (8): load_clean_windows(), condition_gbt_bandpass(), inject_synthetic_signal(), whiten_and_bandpass_gw(), run_exp_050_reserved_scan_discovery_and_paired_stats(), load_wins(), test_blind_injector_and_rust_dedrift(), test_gbt_bandpass_removes_dc_spike_and_edges()

### Community 62 - "auditory_lab.py"
Cohesion: 0.21
Nodes (10): _bandpass_audio(), build_auditory_library(), _export_wav_and_mp3(), _normalize_pcm16(), _resample_speed(), _save_audio_spectrogram(), _spectral_gate_denoise(), _timeseries_to_audio_pitch() (+2 more)

### Community 63 - "matplotlib_pyplot"
Cohesion: 0.14
Nodes (9): crc8(), hamming74_decode(), hamming74_encode(), run_exp_035_036_037_nexus_ssh(), run_protocol_trial(), _simulate_fdm_coupled_burst(), integrate(), run_exp_003() (+1 more)

### Community 64 - "typing"
Cohesion: 0.16
Nodes (4): run_continuum_suite(), verify_genesis_physics(), test_continuum_schwarzschild_and_morris_thorne(), test_genesis_klein_gordon_invariants()

### Community 65 - "unknown_signals.py"
Cohesion: 0.17
Nodes (5): analyze_unknown_signal(), lempel_ziv_complexity(), run_exp_029_030_033_unknown_signals_and_ood(), run_exp_031_cross_observatory_lagged_spaceweather(), zlib_compressibility_ratio()

### Community 66 - "bios.py"
Cohesion: 0.17
Nodes (8): evaluate_three_observers(), generate_planetary_benchmark(), add_world(), gibbs_free_energy_kj(), solve_abiotic_equilibrium(), obj(), add_case(), test_observer_bias_vs_agnostic_benchmark()

### Community 67 - "observatory.py"
Cohesion: 0.15
Nodes (4): build_observatory_snapshot(), make_handler(), do_GET(), _send_json()

### Community 70 - "load_ligo_strain"
Cohesion: 0.18
Nodes (4): load_ligo_strain(), run_exp_009_gw170814_3detector(), sonify_timeseries(), sonify_waterfall()

### Community 71 - "bridge.py"
Cohesion: 0.35
Nodes (9): _run_cli(), run_continuum(), run_dedrift(), run_genesis(), run_iq_check(), run_nexus(), run_psd(), transmit_bits() (+1 more)

### Community 72 - "historical_lab.py"
Cohesion: 0.23
Nodes (5): analyze_real_gw170817_and_gw190521(), analyze_real_tabbys_star_kepler(), run_exp_028_historical_lab(), run_historical_reconstructions(), _matched_filter_complex()

### Community 73 - "main"
Cohesion: 0.27
Nodes (4): InternalScientificCommittee, run_exp_038_partial_observability_limits(), save_phenomena_registry(), main()

### Community 74 - "run_exp_025_gw170814_closure_fix"
Cohesion: 0.22
Nodes (4): _chirp_template(), compute_paired_bootstrap_and_poisson_audit(), _parabolic_peak(), run_exp_025_gw170814_closure_fix()

### Community 75 - "run_portal_phase_diagram_and_bridge"
Cohesion: 0.25
Nodes (4): 2. The Eight Interoperable Modules, BlindPhysicistAgent, run_portal_phase_diagram_and_bridge(), test_nexus_energy_conservation_and_resonant_bridge()

### Community 76 - "test_cortex_and_bios.py"
Cohesion: 0.22
Nodes (4): run_gray_scott_morphogenesis(), test_cortex_unsupervised_ensemble_separates_unseen_signal(), test_gibbs_minimization_conservation_and_nonnegativity(), test_gray_scott_self_organization()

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

### Community 88 - "PROJECT AXIOM — Experimental Log & Measured Results (`EXPERIMENTS.md`)"
Cohesion: 0.25
Nodes (7): EXP-001 — Real GBT Voyager 1 Recovery & Blind SETI Benchmark (`results/exp_001_voyager_and_blind_seti.json`), EXP-002 — Observer-Bias vs. Agnostic Thermodynamic Biosignatures (`results/exp_002_agnostic_biosignatures.json`), EXP-003 — LIGO GW150914 Multi-Detector Coherent Propagation (`results/exp_003_ligo_gw150914.json`), EXP-004 — Coupled Hidden-Sector Portal & Resonant Bridge (`results/exp_004_hidden_portal_nexus.json`), EXP-005 — Quantum Channels, Klein-Gordon Lattice & Continuum Audits (`results/exp_005_quantum_and_continuum.json`), Phase II Campaign Summary (`EXP-006` through `EXP-024`), PROJECT AXIOM — Experimental Log & Measured Results (`EXPERIMENTS.md`)

### Community 91 - "PROJECT AXIOM — Master Architecture Plan (`AXIOM_MASTER_PLAN.md`)"
Cohesion: 0.33
Nodes (5): 1. System Architecture, 3. Tensor & Data Representation, 4. Long-Term Roadmap, 5. Phase II Ecosystem Additions (`JackStar Observatory — Powered by AXIOM`), PROJECT AXIOM — Master Architecture Plan (`AXIOM_MASTER_PLAN.md`)

### Community 92 - "PROJECT AXIOM — Implementation Progress (`PROGRESS.md`)"
Cohesion: 0.50
Nodes (3): Phase I & Phase II Status (`v0.2.0 — JackStar Observatory Ecosystem`), Phase III (EVENT HORIZON — `v0.3.0`) Complete Deliverables, PROJECT AXIOM — Implementation Progress (`PROGRESS.md`)

## Knowledge Gaps
- **11 isolated node(s):** `axiom-engine`, `axiom-framework`, `Minkowski`, `MorrisThorne`, `Schwarzschild` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 547 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `datasets` connect `gbt_abac_on2_0013` to `ligo_gw150914_h1`, `ligo_gw150914_l1`, `lofar_road_zenodo_meta`, `nasa_exoplanets_k218b`, `nasa_exoplanets_pscomppars`, `nasa_exoplanets_transitspec`, `voyager1_gbt_2020`, `unreachable_sources`, `datasets`, `gbt_abac_off1_0012`, `gbt_abac_off2_0014`, `gbt_hires_off1_0012`, `gbt_hires_on1_0011`, `ligo_gw170814_h1`, `ligo_gw170814_l1`, `noaa_f107_solar_flux`, `noaa_goes_xrays_7d`, `noaa_planetary_kp`, `gbt_abacad_off3_0016`, `gbt_abacad_on3_0015`, `ligo_gw170817_h1`, `ligo_gw170817_l1`, `ligo_gw190521_h1`, `ligo_gw190521_l1`, `mast_kepler_tabby_q16`, `noaa_rtsw_mag_1m`, `noaa_rtsw_wind_1m`, `virgo_gw170817_v1`, `virgo_gw190521_v1`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `find_repo_root()` (e.g. with `main()` and `main()`) actually correct?**
  _`find_repo_root()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `axiom-engine`, `axiom-framework`, `Minkowski` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `main.rs` be split into smaller, more focused modules?**
  _Cohesion score 0.1038961038961039 - nodes in this community are weakly interconnected._
- **Why does `find_repo_root()` connect `find_repo_root` to `json`, `observatory.py`, `phase2_science.py`, `daemon.py`, `atlas.py`, `bridge.py`, `load_ligo_strain`, `main`, `run_exp_022_024_heldout_sensitivity_and_blind_eval`, `export_phase3_desktop_library.py`, `EvidenceOrigin`, `explain.py`, `audit_phase1_and_external_repos`, `auditory_lab.py`, `matplotlib_pyplot`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.10256410256410256 - nodes in this community are weakly interconnected._
- **Why does `BlindPhysicistAgent` connect `run_portal_phase_diagram_and_bridge` to `cortex.py`, `typing`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._