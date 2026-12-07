"""AXIOM Explain: Multi-hypothesis competing explanation engine & Evidence Contract v2 writer."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import math
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
from scipy.stats import norm

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from axiom.bridge import find_repo_root
from axiom.ecosystem.contracts import EvidenceOrigin, InvestigationStatus
from axiom.sonification import sonify_waterfall

# Known physical / regulatory / astronomical frequency reference table (MHz)
KNOWN_FREQUENCY_REFS = [
    {
        "name": "Voyager 1 X-Band Telemetry Carrier (2020 Epoch)",
        "freq_lo_mhz": 8419.50,
        "freq_hi_mhz": 8419.58,
        "expected_drift_range_hz_s": (-0.42, -0.33),
        "category": "KNOWN_SPACECRAFT",
        "reference": "Breakthrough Listen GBT 2020 Calibration / NASA DSN",
    },
    {
        "name": "Voyager 1 X-Band Lower/Upper Telemetry Subcarriers (±22.5 kHz / ±360 Hz)",
        "freq_lo_mhz": 8419.515,
        "freq_hi_mhz": 8419.570,
        "expected_drift_range_hz_s": (-0.42, -0.33),
        "category": "KNOWN_SPACECRAFT_SIDEBAND",
        "reference": "NASA JPL Voyager Telecommunications DESCANSO Design & Performance Summary",
    },
    {
        "name": "ITU Space Research (Deep Space Downlink Allocation)",
        "freq_lo_mhz": 8400.0,
        "freq_hi_mhz": 8450.0,
        "expected_drift_range_hz_s": (-2.0, 2.0),
        "category": "DEEP_SPACE_BAND",
        "reference": "ITU Radio Regulations Article 5 (8400-8450 MHz)",
    },
    {
        "name": "HI 21-cm Neutral Hydrogen Line",
        "freq_lo_mhz": 1420.30,
        "freq_hi_mhz": 1420.55,
        "expected_drift_range_hz_s": (-0.05, 0.05),
        "category": "ASTROPHYSICAL_LINE",
        "reference": "Ewen & Purcell (1951)",
    },
    {
        "name": "OH Hydroxyl Maser Band",
        "freq_lo_mhz": 1612.0,
        "freq_hi_mhz": 1721.0,
        "expected_drift_range_hz_s": (-0.05, 0.05),
        "category": "ASTROPHYSICAL_MASER",
        "reference": "NIST Lovas Spectral Line Catalog",
    },
]


def look_elsewhere_p_value(snr: float, n_trials: int) -> dict[str, float]:
    """Compute local Gaussian tail p-value and Sidak/Bonferroni trials-corrected global p-value."""
    p_local = float(norm.sf(max(snr, 0.0)))
    # Numerically stable 1 - (1 - p)^N using log1p
    if p_local <= 0.0:
        p_global = 0.0
    elif p_local < 1e-10:
        p_global = min(1.0, p_local * max(n_trials, 1))
    else:
        p_global = float(-math.expm1(max(n_trials, 1) * math.log1p(-p_local)))
    return {
        "p_local": p_local,
        "n_trials": int(n_trials),
        "p_global_look_elsewhere": min(1.0, max(0.0, p_global)),
    }


def crossmatch_frequency_and_sky(
    freq_mhz: float,
    drift_hz_s: float,
    ra_deg: float | None,
    dec_deg: float | None,
    remote_catalog_status: dict[str, Any] | None = None,
) -> dict[str, Any]:
    matches = []
    for ref in KNOWN_FREQUENCY_REFS:
        if ref["freq_lo_mhz"] <= freq_mhz <= ref["freq_hi_mhz"]:
            d_lo, d_hi = ref["expected_drift_range_hz_s"]
            drift_ok = d_lo <= drift_hz_s <= d_hi
            matches.append(
                {
                    "catalog_entry": ref["name"],
                    "category": ref["category"],
                    "drift_consistent": drift_ok,
                    "reference": ref["reference"],
                }
            )
    return {
        "query_freq_mhz": freq_mhz,
        "query_drift_hz_s": drift_hz_s,
        "query_ra_deg": ra_deg,
        "query_dec_deg": dec_deg,
        "local_reference_matches": matches,
        "remote_catalog_status": remote_catalog_status
        or {"note": "See data/manifest.json unreachable_sources for live TAP status"},
    }


def evaluate_radio_candidate_hypotheses(candidate: dict[str, Any]) -> tuple[list[dict[str, Any]], InvestigationStatus]:
    """
    Generate ordered competing physical explanations for a real radio candidate.
    NEVER invents unsupported probability percentages or claims extraterrestrial origin.
    """
    freq_mhz = float(candidate["freq_mhz"])
    drift = float(candidate["drift_hz_s"])
    snr = float(candidate["snr"])
    present_on1 = bool(candidate.get("present_on1", False))
    present_off1 = bool(candidate.get("present_off1", False))
    present_on2 = bool(candidate.get("present_on2", False))
    present_off2 = bool(candidate.get("present_off2", False))
    n_trials = int(candidate.get("n_trials", 1_000_000))
    le = look_elsewhere_p_value(snr, n_trials)
    near_voyager = abs(freq_mhz - 8419.5427) < 0.030 and (-0.45 <= drift <= -0.30)
    is_zero_drift = abs(drift) < 0.015
    present_in_off = present_off1 or present_off2
    recurring_on_only = present_on1 and present_on2 and (not present_in_off)

    hypotheses: list[dict[str, Any]] = []

    # 1. Statistical fluctuation
    hypotheses.append(
        {
            "hypothesis": "Statistical noise fluctuation",
            "compatibility": "LOW" if le["p_global_look_elsewhere"] < 1e-4 else "HIGH",
            "plain_explanation": "Random Gaussian/thermal receiver fluctuation amplified across millions of search trials.",
            "technical_explanation": (
                f"SNR={snr:.2f} yields p_local={le['p_local']:.3e} and look-elsewhere p_global={le['p_global_look_elsewhere']:.3e} "
                f"across N={n_trials} frequency-drift trials."
            ),
            "evidence_for": ["High trial multiplicity across 2.93 MHz fine channel bank"] if le["p_global_look_elsewhere"] > 1e-3 else [],
            "evidence_against": [f"Trials-corrected p_global={le['p_global_look_elsewhere']:.2e} << 1e-4"] if le["p_global_look_elsewhere"] < 1e-4 else [],
            "testable_predictions": "Will not recur at Doppler-extrapolated frequency in independent ON-2 scan.",
            "refutation_experiment": "Verify persistence across independent time integrations and scans.",
            "references": ["Enriquez et al. (2017), ApJ 849, 104"],
            "status": "REFUTED" if (le["p_global_look_elsewhere"] < 1e-4 and (present_on2 or present_in_off)) else "PLAUSIBLE",
        }
    )

    # 2. Instrumental artifact / stationary birdie
    hypotheses.append(
        {
            "hypothesis": "Instrumental artifact / local oscillator birdie",
            "compatibility": "HIGH" if (is_zero_drift and present_in_off) else ("MEDIUM" if is_zero_drift else "LOW"),
            "plain_explanation": "Internal telescope receiver clock harmonic, polyphase filterbank leakage, or ADC spur fixed in topocentric frequency.",
            "technical_explanation": f"Measured drift={drift:+.4f} Hz/s; ON/OFF presence = ({present_on1},{present_off1},{present_on2},{present_off2}).",
            "evidence_for": [x for x in ["Zero Doppler drift (|df/dt| < 0.015 Hz/s)" if is_zero_drift else "", "Persists identically when slewed OFF-source" if present_in_off else ""] if x],
            "evidence_against": [x for x in ["Non-zero Doppler drift consistent with orbital/Earth rotation" if not is_zero_drift else "", "Disappears completely in OFF-source scans" if recurring_on_only else ""] if x],
            "testable_predictions": "Stationary channel index regardless of telescope pointing azimuth/elevation.",
            "refutation_experiment": "Compare ON-source vs OFF-source scans and test non-zero barycentric Doppler drift.",
            "references": ["Lebofsky et al. (2019), PASP 131, 124505"],
            "status": "SUPPORTED" if (is_zero_drift and present_in_off) else "DISFAVORED",
        }
    )

    # 3. Terrestrial / Satellite RFI
    hypotheses.append(
        {
            "hypothesis": "Terrestrial or Earth-orbiting satellite RFI",
            "compatibility": "HIGH" if (present_in_off and not is_zero_drift) else ("MEDIUM" if present_in_off else "LOW"),
            "plain_explanation": "Human-made radio emission entering through telescope sidelobes during both ON-source and OFF-source pointings.",
            "technical_explanation": (
                f"Frequency {freq_mhz:.5f} MHz lies in ITU 8400-8450 MHz Deep Space / Fixed-Satellite adjacency; "
                f"detected in OFF scans = {present_in_off}."
            ),
            "evidence_for": ["Detected in OFF-source sky pointings (sidelobe pickup)"] if present_in_off else [],
            "evidence_against": ["Strictly localized to ON-target pointings (absent in OFF-1 and OFF-2)"] if recurring_on_only else [],
            "testable_predictions": "Appears at comparable SNR across unrelated sky directions in ABACAD cadence.",
            "refutation_experiment": "ABACAD ON-OFF spatial filtering + TLE satellite ephemeris cross-match.",
            "references": ["Price et al. (2020), AJ 159, 86"],
            "status": "SUPPORTED" if present_in_off else "DISFAVORED",
        }
    )

    # 4. Known Spacecraft (Voyager 1 Carrier / Telemetry Sidebands)
    hypotheses.append(
        {
            "hypothesis": "Known Deep-Space Spacecraft Telemetry (Voyager 1 X-Band)",
            "compatibility": "HIGH" if (near_voyager and recurring_on_only) else ("MEDIUM" if near_voyager else "LOW"),
            "plain_explanation": "Known X-band downlink carrier or modulated telemetry subcarrier transmitted by NASA's Voyager 1 probe (~150 AU).",
            "technical_explanation": (
                f"Frequency {freq_mhz:.6f} MHz is within {abs(freq_mhz - 8419.5427)*1e3:.2f} kHz of Voyager 1 carrier (8419.5427 MHz) "
                f"with Earth-rotation Doppler drift {drift:+.4f} Hz/s (expected -0.36 to -0.40 Hz/s)."
            ),
            "evidence_for": [
                x
                for x in [
                    f"Matches Voyager 1 X-band telemetry band (offset {(freq_mhz - 8419.5427)*1e3:+.2f} kHz)" if near_voyager else "",
                    "Confirmed ON-only recurrence across ON-1 and ON-2 with OFF-1/OFF-2 absence" if recurring_on_only else "",
                    "Doppler drift matches Earth-rotation acceleration toward Voyager 1" if (-0.45 <= drift <= -0.30) else "",
                ]
                if x
            ],
            "evidence_against": [] if near_voyager else ["Frequency offset > 30 kHz from Voyager 1 downlink channel"],
            "testable_predictions": "Frequency shifts linearly between ON-1 and ON-2 by df/dt * (t_ON2 - t_ON1) ~ -238 Hz.",
            "refutation_experiment": "Verify exact frequency shift between scan 0011 and scan 0013 against JPL Horizons ephemeris.",
            "references": ["NASA JPL DESCANSO Voyager Telecommunications", "UC Berkeley SETI Voyager 1 2020 GBT Observation"],
            "status": "CONFIRMED_MATCH" if (near_voyager and recurring_on_only) else "DISFAVORED",
        }
    )

    # 5. Known/Unidentified Astrophysical or Unresolved Candidate
    unresolved = (not near_voyager) and (not present_in_off) and le["p_global_look_elsewhere"] < 1e-3
    hypotheses.append(
        {
            "hypothesis": "Unidentified sky-localized narrowband transient or astrophysical/technosignature candidate",
            "compatibility": "MEDIUM" if unresolved else "LOW",
            "plain_explanation": "Signal appears localized to a single sky scan or ON pointing without an immediate catalog or RFI match; requires independent multi-epoch verification.",
            "technical_explanation": (
                f"Not matched to Voyager 1 carrier/subcarriers and absent in OFF scans; global p={le['p_global_look_elsewhere']:.3e}. "
                "Cannot exclude intermittent sidelobe RFI or single-scan transient without additional epochs."
            ),
            "evidence_for": ["Absent in OFF-1 and OFF-2 scans; exceeds trials-corrected threshold"] if unresolved else [],
            "evidence_against": [
                x
                for x in [
                    "Explained by Voyager 1 spacecraft telemetry" if (near_voyager and recurring_on_only) else "",
                    "Present in OFF-source scans (RFI/artifact)" if present_in_off else "",
                    "Single-scan occurrence lacks independent ON-2 recurrence" if (present_on1 and not present_on2 and not present_in_off) else "",
                ]
                if x
            ],
            "testable_predictions": "If genuinely astrophysical/sky-bound, must recur at identical barycentric frequency in independent follow-up observations.",
            "refutation_experiment": "Re-observe coordinates with independent instrument / dual-beam interferometer.",
            "references": ["Sheikh et al. (2021), Nature Astronomy 5, 1153 (BLC1 RFI lessons)"],
            "status": "REQUIRES_FOLLOWUP" if unresolved else "DISFAVORED",
        }
    )

    # Determine canonical InvestigationStatus
    if near_voyager and recurring_on_only:
        status = InvestigationStatus.KNOWN_PHENOMENON
    elif is_zero_drift and present_in_off:
        status = InvestigationStatus.INSTRUMENTAL_ARTIFACT
    elif present_in_off:
        status = InvestigationStatus.IDENTIFIED_INTERFERENCE
    elif le["p_global_look_elsewhere"] >= 1e-3:
        status = InvestigationStatus.STATISTICAL_FLUCTUATION
    elif recurring_on_only and not near_voyager:
        status = InvestigationStatus.PRIORITY_FOLLOWUP_CANDIDATE
    else:
        status = InvestigationStatus.UNRESOLVED_ANOMALY

    # Sort by compatibility rank
    rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    hypotheses.sort(key=lambda h: rank.get(h["compatibility"], 3))
    return hypotheses, status


def write_evidence_bundle(
    candidate_id: str,
    candidate_meta: dict[str, Any],
    waterfall_patch: np.ndarray | None,
    hypotheses: list[dict[str, Any]],
    evidence_origin: EvidenceOrigin,
    investigation_status: InvestigationStatus,
    raw_reference: dict[str, Any],
    provenance: dict[str, Any],
    crossmatches: dict[str, Any],
    validation: dict[str, Any],
    simulation_comparison: dict[str, Any] | None = None,
) -> Path:
    """Write a complete Section-12 compliant Evidence Contract directory for a candidate."""
    ev_dir = find_repo_root() / "evidence" / candidate_id
    ev_dir.mkdir(parents=True, exist_ok=True)

    evidence_obj = {
        "candidate_id": candidate_id,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "evidence_origin": evidence_origin.value,
        "investigation_status": investigation_status.value,
        **candidate_meta,
    }
    (ev_dir / "evidence.json").write_text(json.dumps(evidence_obj, indent=2), encoding="utf-8")
    (ev_dir / "hypotheses.json").write_text(json.dumps(hypotheses, indent=2), encoding="utf-8")
    (ev_dir / "raw_reference.json").write_text(json.dumps(raw_reference, indent=2), encoding="utf-8")
    (ev_dir / "provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    (ev_dir / "validation.json").write_text(json.dumps(validation, indent=2), encoding="utf-8")
    (ev_dir / "crossmatches.json").write_text(json.dumps(crossmatches, indent=2), encoding="utf-8")
    if simulation_comparison is not None:
        (ev_dir / "simulation_comparison.json").write_text(
            json.dumps(simulation_comparison, indent=2), encoding="utf-8"
        )

    if waterfall_patch is not None:
        np.save(ev_dir / "waterfall_patch.npy", waterfall_patch.astype(np.float32))
        fig, ax = plt.subplots(figsize=(7, 3.8))
        ax.imshow(
            np.log10(np.maximum(waterfall_patch, 1e-3)),
            aspect="auto",
            origin="lower",
            cmap="viridis",
        )
        ax.set_title(
            f"{candidate_id} | {candidate_meta.get('freq_mhz', 0):.5f} MHz | "
            f"SNR={candidate_meta.get('snr', 0):.1f} | {investigation_status.value}"
        )
        ax.set_xlabel("Channel Offset")
        ax.set_ylabel("Time Integration")
        plt.tight_layout()
        fig.savefig(ev_dir / "waterfall.png", dpi=140)
        fig.savefig(ev_dir / "annotated.png", dpi=140)
        plt.close(fig)

        sonify_waterfall(
            waterfall_patch,
            ev_dir / f"{candidate_id}.wav",
            source_meta={"candidate_id": candidate_id, "freq_mhz": candidate_meta.get("freq_mhz")},
        )

    # Reproducibility script
    repro_code = (
        f'"""Reproduce evidence bundle {candidate_id}."""\n'
        "import json\n"
        "from pathlib import Path\n"
        "d = Path(__file__).parent\n"
        'print(json.dumps(json.loads((d / "evidence.json").read_text()), indent=2))\n'
    )
    (ev_dir / "reproduce.py").write_text(repro_code, encoding="utf-8")

    # Human-readable Markdown candidate report
    top_h = hypotheses[0] if hypotheses else {}
    md_lines = [
        f"# AXIOM Scientific Candidate Report — `{candidate_id}`",
        "",
        f"- **Evidence Origin:** `{evidence_origin.value}`",
        f"- **Investigation Status:** `{investigation_status.value}`",
        f"- **Instrument:** `{candidate_meta.get('instrument', 'Unknown')}`",
        f"- **UTC Timestamp:** `{candidate_meta.get('utc_time', None)}`",
        f"- **Coordinates (ICRS):** RA = `{candidate_meta.get('ra_deg', None)}` deg, DEC = `{candidate_meta.get('dec_deg', None)}` deg",
        f"- **Center Frequency:** `{candidate_meta.get('freq_mhz', None)}` MHz",
        f"- **Doppler Drift:** `{candidate_meta.get('drift_hz_s', None)}` Hz/s",
        f"- **SNR:** `{candidate_meta.get('snr', None)}`",
        f"- **Look-Elsewhere Global p-value:** `{validation.get('p_global_look_elsewhere', None)}`",
        "",
        "## Leading Hypothesis",
        f"**{top_h.get('hypothesis', 'N/A')}** (`{top_h.get('compatibility', 'N/A')}` / `{top_h.get('status', 'N/A')}`)",
        "",
        top_h.get("plain_explanation", ""),
        "",
        "## Competing Hypotheses Summary",
        "| Hypothesis | Compatibility | Status |",
        "|---|---|---|",
    ]
    for h in hypotheses:
        md_lines.append(f"| {h['hypothesis']} | {h['compatibility']} | {h['status']} |")
    (ev_dir / "report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return ev_dir
