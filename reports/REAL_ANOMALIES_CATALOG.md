# Real Anomalies & Candidates Catalog (`REAL_ANOMALIES_CATALOG.md`)

All entries below originate exclusively from **real observations** (`REAL_OBSERVATION`) acquired from the Green Bank Telescope Breakthrough Listen ABAC cadence (`0011` ON-1, `0012` OFF-1, `0013` ON-2, `0014` OFF-2; `3,774,880` channels scanned; `N_trials = 57,566,920` per scan). Every candidate has a complete Evidence Contract directory under `evidence/<candidate_id>/` including `evidence.json`, `hypotheses.json`, `waterfall.png`, `report.md`, `reproduce.py`, and `.wav` sonification.

| Candidate ID | Origin | Status | Freq (MHz) | SNR | Drift (Hz/s) | ABAC (`O1 F1 O2 F2`) | ON1→ON2 Shift (Hz) | Global $p$ | Leading Hypothesis | Evidence Bundle |
|---|---|---|---|---|---|---|---|---|---|---|
| `AX-RF-000001` | `REAL_OBSERVATION` | `KNOWN_PHENOMENON` | `8419.542731` | `558.3` | `-0.350` | `1010` | `-237.49` | `0.00e+00` | Known Deep-Space Spacecraft Telemetry (Voyager 1 X-Band) | `evidence/AX-RF-000001/` |
| `AX-RF-000002` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8418.661661` | `12.0` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000002/` |
| `AX-RF-000003` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8419.591790` | `11.8` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000003/` |
| `AX-RF-000004` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8419.341328` | `11.3` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000004/` |
| `AX-RF-000005` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8419.843574` | `11.2` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000005/` |
| `AX-RF-000006` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8420.241818` | `11.1` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000006/` |
| `AX-RF-000007` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8420.334762` | `11.0` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000007/` |
| `AX-RF-000008` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8420.949602` | `11.0` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000008/` |
| `AX-RF-000009` | `REAL_OBSERVATION` | `INSTRUMENTAL_ARTIFACT` | `8418.913811` | `11.0` | `+0.000` | `0100` | `null` | `0.00e+00` | Instrumental artifact / local oscillator birdie | `evidence/AX-RF-000009/` |

## Non-Electromagnetic Real Event Verification

- **`AX-GW-170814` (`REAL_OBSERVATION` / `KNOWN_PHENOMENON`)**: LIGO Hanford (`H1`), Livingston (`L1`), and Virgo (`V1`) binary black hole merger (`GW170814`). Recovered `H1–L1` lag `8.057 ms` (`r = -0.301`), `H1–V1` lag `23.926 ms`, `L1–V1` lag `-21.240 ms` — all three baselines strictly causal. Sonification exported to `evidence/AX-GW-170814/gw170814_h1.wav`.

## Unresolved Priority Candidates Count

- **`UNRESOLVED_ANOMALY`:** `0`
- **`PRIORITY_FOLLOWUP_CANDIDATE`:** `0`

Per PROJECT AXIOM methodology, zero unresolved extraterrestrial or novel-physics candidates are reported because every high-SNR signal in the analyzed band was accounted for either by Voyager 1's known X-band telemetry (`1010`) or by stationary zero-drift OFF-scan instrumental birdies (`0100`).
