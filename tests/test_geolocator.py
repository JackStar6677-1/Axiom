"""Regression & scientific integrity tests for AXIOM GEOLOCATOR (EXP-051)."""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document

from axiom.bridge import find_repo_root
from axiom.geolocator import (
    angular_separation_deg,
    earth_rotation_doppler_drift_hz_s,
    gbt_beam_fwhm_arcmin,
    replay_off1_pointing_in_astrocontrol,
)


def test_geolocator_spherical_beam_and_earth_doppler_physics() -> None:
    # Exact 1.000 deg North offset between ON-1 (Voyager 1) and OFF-1 (0012)
    sep = angular_separation_deg(258.16867, 12.40378, 258.16868, 13.40378)
    assert abs(sep - 1.0) < 1e-3

    # GBT 100 m dish Airy FWHM at 8.4195 GHz should be ~1.49 arcmin
    fwhm = gbt_beam_fwhm_arcmin(8.4195, dish_diameter_m=100.0)
    assert 1.35 < fwhm < 1.65

    # Sidereal emitter viewed from GBT (lat 38.43 deg, dec +13.40 deg) at HA=-55 deg has negative drift ~ -0.4 Hz/s
    drift = earth_rotation_doppler_drift_hz_s(8.4195e9, lat_deg=38.4331, dec_deg=13.4038, hour_angle_deg=-55.0)
    assert -0.65 < drift < -0.25


def test_geolocator_astrocontrol_virtual_replay_is_simulated_instrument() -> None:
    res = replay_off1_pointing_in_astrocontrol(az_deg=93.45, el_deg=26.13)
    assert res["evidence_origin"] == "SIMULATED_INSTRUMENT"
    assert res["source_system"] == "ASTROCONTROLSIM"
    assert res["payload"]["antennas_confirmed"] == 50
    assert abs(res["payload"]["mean_confirmed_az_deg"] - 93.45) < 0.01
    assert abs(res["payload"]["mean_confirmed_el_deg"] - 26.13) < 0.01


def test_geolocator_exp051_verified_off1_resolution_and_desktop_exports() -> None:
    root = find_repo_root()
    summary_path = root / "results" / "geolocator" / "geolocator_off1_summary.json"
    assert summary_path.exists()
    s = json.loads(summary_path.read_text(encoding="utf-8"))

    # True OFF-1 DEC (+13.4038) must NOT match ON-1 (+12.4038)
    off1 = s["coordinates_verified"]["scans"]["OFF1_0012"]
    on1 = s["coordinates_verified"]["scans"]["ON1_0011"]
    assert abs((off1["dec_deg"] - on1["dec_deg"]) - 1.0) < 0.01

    # Continuum surge + time-normalized narrowband control eliminates all 79 OFF-1 spikes
    tn = s["continuum_and_forensics"]["time_normalized_narrowband_control"]
    assert s["continuum_and_forensics"]["peak_continuum_ratio_vs_on1"] > 3.5
    assert tn["OFF1_0012"]["channels_ge_6sigma"] == 0
    assert tn["ON1_0011_VOYAGER1_CONTROL"]["channels_ge_10sigma"] > 10

    # Real BLP23 GUPPI RAW HTTP Range polarimetry & July 2020 historical TLEs
    assert s["blp23_raw_polarimetry"]["http_range_206_verified"] is True
    assert s["blp23_raw_polarimetry"]["voyager1_polarization_calibrator"]["V_over_I_circular"] > 0.6
    assert s["historical_satellites_july2020"]["total_historical_tles_loaded"] >= 500
    assert s["historical_satellites_july2020"]["satellites_inside_1deg_of_off1"] == 0

    # Check Desktop 12_GEOLOCALIZACION deliverables when present on owner workstation
    desk_geo = Path.home() / "Desktop" / "AXIOM" / "12_GEOLOCALIZACION"
    if desk_geo.exists():
        expected = [
            "INVESTIGACION_OFF1.docx",
            "MAPA_CELESTE.html",
            "MAPA_TERRESTRE.html",
            "RECONSTRUCCION_ORBITAL_3D.html",
            "COORDENADAS_VERIFICADAS.json",
            "SATELITES_CANDIDATOS.csv",
            "OBJETOS_ASTRONOMICOS.csv",
            "HIPOTESIS_DE_ORIGEN.md",
            "CRONOLOGIA_UTC.md",
        ]
        for fname in expected:
            fp = desk_geo / fname
            assert fp.exists() and fp.stat().st_size > 200, f"Missing or empty {fp}"
        doc = Document(str(desk_geo / "INVESTIGACION_OFF1.docx"))
        assert len(doc.paragraphs) > 10 and len(doc.tables) >= 2
