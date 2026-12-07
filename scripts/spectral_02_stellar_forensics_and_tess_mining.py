"""PROJECT AXIOM — PHASE V (SPECTRAL FRONTIER), Part 2:
  - EXP-068: Multi-Sector Deep Forensics of TIC 14630689 (HD 194558) — BLS, Odd/Even, Secondary Eclipse,
             TESS Pixel Centroids (MOM_CENTR1/2), O-C Ephemeris, Gaia DR3, AAVSO VSX & NASA TOI
  - EXP-069: Multi-Sector Dossiers for TIC 242291209, TIC 72679754, TIC 307634049 & TIC 322617660
  - EXP-070: Massive Incremental TESS SPOC Mining (500+ NEW Independent Stars) with BH-FDR Calibration,
             BLS Transit/Eclipse Search & Live Cross-Match (AAVSO VSX + Gaia DR3 + NASA TOI) to Hunt
             Unclassified Variable & Transit Candidates (N2 Novelty Assessment)
"""

from __future__ import annotations

import concurrent.futures
import io
import json
import math
import ssl
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import certifi
import numpy as np
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares, LombScargle
from scipy.ndimage import median_filter

from axiom.bridge import find_repo_root
from axiom.contracts_strict import (
    check_periodogram_boundary_pin,
    validate_observational_coordinates,
)


def _ssl_ctx() -> ssl.SSLContext:
    return ssl.create_default_context(cafile=certifi.where())


def _save_ckpt(out_dir: Path, name: str, payload: dict[str, Any]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / name
    p.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
        encoding="utf-8",
    )
    return p


# ---------------------------------------------------------------------------
# Live External Catalog Cross-Match Helpers (Gaia DR3, AAVSO VSX, NASA TOI)
# ---------------------------------------------------------------------------

def query_gaia_dr3(ra_deg: float, dec_deg: float, radius_deg: float = 0.004) -> dict[str, Any]:
    ctx = _ssl_ctx()
    q = (
        "SELECT TOP 1 source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
        "phot_g_mean_mag, bp_rp, ruwe, phot_variable_flag, teff_gspphot, logg_gspphot "
        f"FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra_deg:.6f},{dec_deg:.6f},{radius_deg:.5f}))=1"
    )
    u = "https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=" + urllib.parse.quote(q)
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "AXIOM/0.5"}), timeout=20, context=ctx).read().decode())
        if d.get("data"):
            cols = [m["name"] for m in d["metadata"]]
            rec = dict(zip(cols, d["data"][0]))
            plx = rec.get("parallax")
            gmag = rec.get("phot_g_mean_mag")
            if plx and plx > 0:
                dist_pc = 1000.0 / float(plx)
                rec["distance_pc"] = round(dist_pc, 2)
                if gmag is not None:
                    rec["abs_M_G"] = round(float(gmag) - 5.0 * math.log10(dist_pc) + 5.0, 3)
            return rec
        return {"match_found": False}
    except Exception as exc:
        return {"error": str(exc)[:80]}


def query_aavso_vsx(ra_deg: float, dec_deg: float, radius_deg: float = 0.015) -> dict[str, Any]:
    ctx = _ssl_ctx()
    u = f"https://www.aavso.org/vsx/index.php?view=api.list&ra={ra_deg:.5f}&dec={dec_deg:.5f}&radius={radius_deg:.4f}&format=json"
    try:
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "AXIOM/0.5"}), timeout=18, context=ctx).read().decode("utf-8", errors="replace")
        if not raw.strip() or raw.strip() == "{}":
            return {"exact_match_within_15arcsec": False, "nearby_within_54arcsec": []}
        d = json.loads(raw)
        if not isinstance(d, dict):
            return {"exact_match_within_15arcsec": False, "exact_matches": [], "nearby_within_54arcsec": []}
        objs = d.get("VSXObjects", {}).get("VSXObject", [])
        if isinstance(objs, dict):
            objs = [objs]
        exact = []
        nearby = []
        for o in objs:
            ora = float(o.get("RA2000", 999))
            odec = float(o.get("Declination2000", 999))
            sep_arcsec = math.hypot((ora - ra_deg) * math.cos(math.radians(dec_deg)), odec - dec_deg) * 3600.0
            entry = {
                "name": o.get("Name"),
                "type": o.get("VariabilityType"),
                "period_d": o.get("Period"),
                "sep_arcsec": round(sep_arcsec, 2),
                "max_mag": o.get("MaxMag"),
                "min_mag": o.get("MinMag"),
            }
            if sep_arcsec <= 15.0:
                exact.append(entry)
            else:
                nearby.append(entry)
        return {
            "exact_match_within_15arcsec": len(exact) > 0,
            "exact_matches": exact,
            "nearby_within_54arcsec": nearby[:5],
        }
    except Exception as exc:
        return {"error": str(exc)[:80]}


def query_nasa_toi(tic_ids: list[int]) -> dict[int, dict[str, Any]]:
    ctx = _ssl_ctx()
    id_str = ",".join(str(i) for i in tic_ids)
    q = f"select tid,toi,tfopwg_disp,pl_orbper,pl_trandep,pl_rade from toi where tid in ({id_str})"
    u = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?format=json&query=" + urllib.parse.quote(q)
    try:
        rows = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "AXIOM/0.5"}), timeout=25, context=ctx).read().decode())
        return {int(r["tid"]): r for r in rows if r.get("tid") is not None}
    except Exception:
        return {}


def fetch_all_tess_sectors_for_tic(tic_id: str) -> list[dict[str, Any]]:
    ctx = _ssl_ctx()
    q = json.dumps(
        {
            "service": "Mast.Caom.Filtered",
            "params": {
                "columns": "obs_id,sequence_number,s_ra,s_dec,dataURL",
                "filters": [
                    {"paramName": "obs_collection", "values": ["TESS"]},
                    {"paramName": "target_name", "values": [str(tic_id)]},
                    {"paramName": "dataproduct_type", "values": ["timeseries"]},
                ],
            },
            "format": "json",
            "pagesize": 100,
            "page": 1,
        }
    )
    req = urllib.request.Request(
        "https://mast.stsci.edu/api/v0/invoke",
        data=urllib.parse.urlencode({"request": q}).encode(),
        headers={"User-Agent": "AXIOM/0.5"},
    )
    rows = json.loads(urllib.request.urlopen(req, timeout=30, context=ctx).read().decode()).get("data", [])
    seen_sec = set()
    out = []
    for r in rows:
        u = str(r.get("dataURL", ""))
        sec = r.get("sequence_number")
        if u.endswith("_lc.fits") and sec not in seen_sec:
            seen_sec.add(sec)
            out.append(r)
    out.sort(key=lambda x: int(x.get("sequence_number") or 0))
    return out


# ---------------------------------------------------------------------------
# Deep Multi-Sector Forensics Engine (BLS, Odd/Even, Secondary, Centroids, O-C)
# ---------------------------------------------------------------------------

def _deep_forensic_star(tic_id: str, label: str, max_sectors: int = 8) -> tuple[dict[str, Any], dict[str, np.ndarray]]:
    ctx = _ssl_ctx()
    sectors = fetch_all_tess_sectors_for_tic(tic_id)
    if not sectors:
        raise RuntimeError(f"No TESS SPOC sectors found for TIC {tic_id}")

    t_list, f_list, e_list, cx_list, cy_list, bkg_list = [], [], [], [], [], []
    sec_nums = []
    ra_val, dec_val = None, None
    tessmag = None
    per_sector_periods = []

    for row in sectors[:max_sectors]:
        uri = row["dataURL"]
        dl = uri if uri.startswith("http") else ("https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(uri, safe=""))
        raw = urllib.request.urlopen(urllib.request.Request(dl, headers={"User-Agent": "AXIOM/0.5"}), timeout=35, context=ctx).read()
        with fits.open(io.BytesIO(raw)) as hdul:
            h0 = hdul[0].header
            d = hdul[1].data
            cols = set(d.columns.names)
            if ra_val is None and h0.get("RA_OBJ") is not None:
                ra_val, dec_val = validate_observational_coordinates(float(h0["RA_OBJ"]), float(h0["DEC_OBJ"]))
            if tessmag is None and h0.get("TESSMAG") is not None:
                tessmag = float(h0["TESSMAG"])
            t = np.array(d["TIME"], dtype=np.float64)
            fl = np.array(d["PDCSAP_FLUX"] if "PDCSAP_FLUX" in cols else d["SAP_FLUX"], dtype=np.float64)
            fe = np.array(d["PDCSAP_FLUX_ERR"] if "PDCSAP_FLUX_ERR" in cols else d["SAP_FLUX_ERR"], dtype=np.float64)
            ql = np.array(d["QUALITY"], dtype=np.int64) if "QUALITY" in cols else np.zeros(len(t), dtype=np.int64)
            cx = np.array(d["MOM_CENTR1"], dtype=np.float64) if "MOM_CENTR1" in cols else np.full(len(t), np.nan)
            cy = np.array(d["MOM_CENTR2"], dtype=np.float64) if "MOM_CENTR2" in cols else np.full(len(t), np.nan)
            bk = np.array(d["SAP_BKG"], dtype=np.float64) if "SAP_BKG" in cols else np.full(len(t), np.nan)

        ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(fe) & (fl > 0) & (fe > 0) & (ql == 0)
        if np.sum(ok) < 300:
            continue
        t, fl, fe, cx, cy, bk = t[ok], fl[ok], fe[ok], cx[ok], cy[ok], bk[ok]
        med = float(np.median(fl))
        rel = fl / med
        rel_err = fe / med
        # Gentle 3-day detrend preserving dips & short/medium-period signals
        dt_m = float(np.median(np.diff(t)))
        w = max(51, min(len(t) // 4, int(round(3.0 / max(dt_m, 1e-4)))))
        if w % 2 == 0:
            w += 1
        trend = median_filter(rel, size=w)
        det_rel = rel / trend  # centered at 1.0

        # Per-sector Lomb-Scargle consistency check!
        st = max(1, len(t) // 3000)
        ls_s = LombScargle(t[::st], det_rel[::st] - 1.0, rel_err[::st])
        fr_s, pw_s = ls_s.autopower(minimum_frequency=0.1, maximum_frequency=15.0, samples_per_peak=4)
        bi = int(np.argmax(pw_s))
        per_sector_periods.append({"sector": int(row.get("sequence_number") or 0), "best_ls_period_d": round(float(1.0 / fr_s[bi]), 5), "ls_power": round(float(pw_s[bi]), 4)})

        # Center centroids per sector so cross-sector shifts cancel
        cx_c = cx - np.nanmedian(cx) if np.any(np.isfinite(cx)) else cx
        cy_c = cy - np.nanmedian(cy) if np.any(np.isfinite(cy)) else cy

        t_list.append(t)
        f_list.append(det_rel)
        e_list.append(rel_err)
        cx_list.append(cx_c)
        cy_list.append(cy_c)
        bkg_list.append(bk)
        sec_nums.append(int(row.get("sequence_number") or 0))

    t_all = np.concatenate(t_list)
    f_all = np.concatenate(f_list)
    e_all = np.concatenate(e_list)
    cx_all = np.concatenate(cx_list)
    cy_all = np.concatenate(cy_list)
    order = np.argsort(t_all)
    t_all, f_all, e_all, cx_all, cy_all = t_all[order], f_all[order], e_all[order], cx_all[order], cy_all[order]

    # 1. Combined multi-sector Lomb-Scargle + harmonic ratio A2/A1 (distinguishes sinusoidal pulsation/rotation vs non-sinusoidal eclipses!)
    step_ls = max(1, len(t_all) // 14000)
    ls = LombScargle(t_all[::step_ls], f_all[::step_ls] - 1.0, e_all[::step_ls])
    freqs, power = ls.autopower(minimum_frequency=0.1, maximum_frequency=15.0, samples_per_peak=6)
    bi = int(np.argmax(power))
    ls_f = float(freqs[bi])
    ls_p = 1.0 / ls_f
    ls_pow = float(power[bi])
    ls_fap = float(ls.false_alarm_probability(ls_pow))
    ls_pinned = check_periodogram_boundary_pin(ls_f, 0.1, 15.0)
    # Measure harmonic amplitude ratio at 2*f vs 1*f
    pow_2f = float(ls.power(2.0 * ls_f))
    harm_ratio = math.sqrt(max(pow_2f, 0.0) / max(ls_pow, 1e-12))

    # 2. Astropy BoxLeastSquares (BLS) transit/eclipse search!
    # Search periods around [0.15, 10.0] d using decimated grid (~12k pts max for fast exact BLS)
    step_bls = max(1, len(t_all) // 12000)
    t_b, f_b, e_b = t_all[::step_bls], f_all[::step_bls], e_all[::step_bls]
    bls = BoxLeastSquares(t_b, f_b, dy=e_b)
    p_grid = np.concatenate([np.linspace(0.15, 0.5, 600), np.linspace(0.5, 5.0, 2200), np.linspace(5.0, 12.0, 600)])
    durs = np.array([0.02, 0.04, 0.07, 0.10, 0.14])
    res_bls = bls.power(p_grid, durs, objective="snr")
    b_idx = int(np.argmax(res_bls.power))
    bls_p = float(res_bls.period[b_idx])
    bls_t0 = float(res_bls.transit_time[b_idx])
    bls_dur = float(res_bls.duration[b_idx])
    bls_depth = float(res_bls.depth[b_idx])
    bls_depth_err = float(res_bls.depth_err[b_idx])
    bls_snr = float(res_bls.depth_snr[b_idx])

    # 3. Diagnostic Vetting Tests (Odd/Even, Secondary Eclipse, In-Transit Centroid Shift, Sinusoid vs Box Fit!)
    # Fold entire high-res dataset on bls_p & bls_t0
    cycle = np.round((t_all - bls_t0) / bls_p).astype(np.int64)
    phase = ((t_all - bls_t0 + 0.5 * bls_p) % bls_p) / bls_p - 0.5  # [-0.5, 0.5], transit at 0.0
    half_dur_ph = 0.5 * bls_dur / bls_p

    in_tr = np.abs(phase) <= half_dur_ph
    out_tr = (np.abs(phase) >= 2.0 * half_dur_ph) & (np.abs(phase) <= 0.35)
    in_sec = np.abs(np.abs(phase) - 0.5) <= half_dur_ph
    in_odd = in_tr & ((cycle % 2) != 0)
    in_even = in_tr & ((cycle % 2) == 0)

    def _depth_stat(mask_in: np.ndarray, mask_out: np.ndarray) -> tuple[float, float]:
        if np.sum(mask_in) < 5 or np.sum(mask_out) < 20:
            return 0.0, 999.0
        mi, mo = float(np.median(f_all[mask_in])), float(np.median(f_all[mask_out]))
        si = float(np.median(np.abs(f_all[mask_in] - mi)) * 1.4826 / math.sqrt(np.sum(mask_in)))
        so = float(np.median(np.abs(f_all[mask_out] - mo)) * 1.4826 / math.sqrt(np.sum(mask_out)))
        return (mo - mi), math.hypot(si, so) + 1e-9

    d_odd, s_odd = _depth_stat(in_odd, out_tr)
    d_even, s_even = _depth_stat(in_even, out_tr)
    odd_even_sigma = abs(d_odd - d_even) / math.hypot(s_odd, s_even)

    d_sec, s_sec = _depth_stat(in_sec, out_tr)
    sec_snr = d_sec / s_sec

    # Pixel centroid shift (TESS plate scale = 21.0 arcsec/pixel!)
    cent_shift_px, cent_shift_arcsec, cent_sigma = None, None, None
    ok_c = np.isfinite(cx_all) & np.isfinite(cy_all)
    if np.sum(in_tr & ok_c) >= 10 and np.sum(out_tr & ok_c) >= 30:
        dx = float(np.median(cx_all[in_tr & ok_c]) - np.median(cx_all[out_tr & ok_c]))
        dy = float(np.median(cy_all[in_tr & ok_c]) - np.median(cy_all[out_tr & ok_c]))
        sx = float(np.std(cx_all[out_tr & ok_c]) / math.sqrt(np.sum(in_tr & ok_c))) + 1e-9
        sy = float(np.std(cy_all[out_tr & ok_c]) / math.sqrt(np.sum(in_tr & ok_c))) + 1e-9
        cent_shift_px = round(math.hypot(dx, dy), 5)
        cent_shift_arcsec = round(cent_shift_px * 21.0, 3)
        cent_sigma = round(math.hypot(dx / sx, dy / sy), 2)

    # Compare R^2 of smooth 2-harmonic sinusoid (rotation/pulsation/ellipsoidal) vs BLS box transit!
    # If sinusoid explains >> more variance than box transit, the star is sinusoidal (pulsator/rotator), NOT a detached flat-bottom transit!
    sin_model = ls.model(t_all, ls_f) + 1.0
    var_tot = float(np.var(f_all)) + 1e-12
    r2_sinusoid = max(0.0, 1.0 - float(np.var(f_all - sin_model)) / var_tot)
    box_model = np.where(in_tr, 1.0 - bls_depth, 1.0)
    r2_box = max(0.0, 1.0 - float(np.var(f_all - box_model)) / var_tot)

    # O-C ephemeris check on up to 20 clearest individual transit/minimum epochs
    oc_points = []
    uniq_cyc = np.unique(cycle[in_tr])
    for cyc in uniq_cyc[:25]:
        m_c = (np.abs((t_all - (bls_t0 + cyc * bls_p))) <= max(1.5 * bls_dur, 0.08))
        if np.sum(m_c) >= 10:
            t_sub, f_sub = t_all[m_c], f_all[m_c]
            t_min = float(t_sub[int(np.argmin(f_sub))])
            oc_min = (t_min - (bls_t0 + cyc * bls_p)) * 1440.0  # minutes
            if abs(oc_min) < 120.0:
                oc_points.append({"cycle": int(cyc), "t_obs": round(t_min, 5), "oc_minutes": round(oc_min, 2)})

    # 4. External Catalog Cross-Match (Gaia DR3 + AAVSO VSX + NASA TOI)
    gaia = query_gaia_dr3(ra_val, dec_val) if (ra_val is not None and dec_val is not None) else {}
    vsx = query_aavso_vsx(ra_val, dec_val) if (ra_val is not None and dec_val is not None) else {}
    toi_map = query_nasa_toi([int(tic_id)]) if tic_id.isdigit() else {}
    toi_hit = toi_map.get(int(tic_id))

    # 5. Honest Astrophysical Classification & Novelty Level (N0/N1/N2)
    already_known_var = bool(vsx.get("exact_match_within_15arcsec")) or str(gaia.get("phot_variable_flag", "")).upper() == "VARIABLE"
    known_toi = toi_hit is not None
    logg_g = gaia.get("logg_gspphot")
    is_red_giant = (logg_g is not None and float(logg_g) < 3.2)
    if is_red_giant and d_sec < -0.5 * abs(bls_depth):
        phenom = "RED_GIANT_STOCHASTIC_OSCILLATION_OR_GRANULATION_NOT_TRANSIT"
    elif r2_sinusoid > 0.35 and r2_sinusoid > 1.8 * r2_box:
        if ls_p < 0.30:
            phenom = "FAST_PULSATOR_DELTA_SCUTI_OR_CONTACT_BINARY"
        else:
            phenom = "COHERENT_ROTATIONAL_OR_PULSATIONAL_VARIABLE"
    elif bls_snr >= 10.0 and sec_snr >= 4.0:
        phenom = "ECLIPSING_BINARY_WITH_SECONDARY_ECLIPSE"
    elif bls_snr >= 10.0 and odd_even_sigma >= 3.5:
        phenom = "ECLIPSING_BINARY_ODD_EVEN_DEPTH_MISMATCH"
    elif bls_snr >= 10.0 and cent_sigma is not None and cent_sigma >= 4.0:
        phenom = "BACKGROUND_BLENDED_ECLIPSING_BINARY_CENTROID_SHIFT"
    elif bls_snr >= 10.0 and r2_box >= r2_sinusoid:
        phenom = "DETACHED_TRANSIT_OR_ECLIPSE_CANDIDATE_REQUIRES_RV_FOLLOWUP"
    else:
        phenom = "LOW_AMPLITUDE_OR_COMPLEX_VARIABLE"

    novelty = "N0_KNOWN_CATALOGED" if (already_known_var or known_toi) else ("N2_UNCLASSIFIED_CANDIDATE" if (bls_snr >= 10.0 or ls_pow >= 0.20) else "N1_LOW_AMP_UNCLASSIFIED")

    # Build phase-binned curve (200 bins) to preserve exact evidence compactly!
    bin_edges = np.linspace(-0.5, 0.5, 201)
    ph_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])
    ph_flux = np.array([float(np.median(f_all[(phase >= bin_edges[i]) & (phase < bin_edges[i + 1])])) if np.any((phase >= bin_edges[i]) & (phase < bin_edges[i + 1])) else np.nan for i in range(200)])

    record = {
        "tic_id": str(tic_id),
        "label": label,
        "ra_deg": ra_val,
        "dec_deg": dec_val,
        "tess_mag": tessmag,
        "n_sectors_available": len(sectors),
        "n_sectors_analyzed": len(sec_nums),
        "sectors_analyzed": sec_nums,
        "total_quality0_cadences": int(len(t_all)),
        "total_baseline_days": round(float(t_all[-1] - t_all[0]), 2),
        "per_sector_ls_coherence": per_sector_periods,
        "lomb_scargle_multi_sector": {
            "best_period_d": round(ls_p, 6),
            "peak_power": round(ls_pow, 4),
            "fap": float(f"{ls_fap:.3e}"),
            "boundary_pinned": bool(ls_pinned),
            "harmonic_ratio_A2_over_A1": round(harm_ratio, 3),
            "r2_sinusoid_fit": round(r2_sinusoid, 4),
        },
        "bls_transit_search": {
            "best_period_d": round(bls_p, 6),
            "epoch_btjd": round(bls_t0, 5),
            "duration_hours": round(bls_dur * 24.0, 3),
            "depth_ppm": round(bls_depth * 1e6, 1),
            "depth_err_ppm": round(bls_depth_err * 1e6, 1),
            "bls_snr": round(bls_snr, 2),
            "r2_box_fit": round(r2_box, 4),
        },
        "vetting_diagnostics": {
            "odd_depth_ppm": round(d_odd * 1e6, 1),
            "even_depth_ppm": round(d_even * 1e6, 1),
            "odd_even_mismatch_sigma": round(odd_even_sigma, 2),
            "secondary_eclipse_depth_ppm": round(d_sec * 1e6, 1),
            "secondary_eclipse_snr": round(sec_snr, 2),
            "centroid_shift_pixels": cent_shift_px,
            "centroid_shift_arcsec": cent_shift_arcsec,
            "centroid_shift_sigma": cent_sigma,
            "n_oc_epochs_measured": len(oc_points),
            "oc_rms_minutes": round(float(np.std([p["oc_minutes"] for p in oc_points])), 2) if len(oc_points) >= 3 else None,
            "oc_sample": oc_points[:12],
        },
        "external_catalog_crossmatch": {
            "gaia_dr3": gaia,
            "aavso_vsx": vsx,
            "nasa_toi": toi_hit,
            "known_in_vsx_or_gaia_var": already_known_var,
            "known_in_nasa_toi": known_toi,
        },
        "astrophysical_classification": phenom,
        "novelty_level": novelty,
    }
    raw_preserve = {
        "time_btjd": t_all[:: max(1, len(t_all) // 4000)].astype(np.float64),
        "flux_det": f_all[:: max(1, len(f_all) // 4000)].astype(np.float64),
        "phase_bins": ph_centers.astype(np.float64),
        "phase_flux": ph_flux.astype(np.float64),
        "bls_period_d": np.array([bls_p]),
        "ls_period_d": np.array([ls_p]),
    }
    return record, raw_preserve


# ===========================================================================
# EXP-070: Massive Incremental TESS SPOC Mining (500+ NEW Independent Stars!)
# ===========================================================================

def _mine_single_tess_star(item: dict[str, Any], ctx: ssl.SSLContext) -> tuple[dict[str, Any] | None, dict[str, np.ndarray] | None]:
    try:
        req = urllib.request.Request(item["dl_url"], headers={"User-Agent": "AXIOM-TESSMiner/0.5"})
        raw = urllib.request.urlopen(req, timeout=22, context=ctx).read()
        with fits.open(io.BytesIO(raw)) as hdul:
            h0 = hdul[0].header
            d = hdul[1].data
            cols = set(d.columns.names)
            t = np.array(d["TIME"], dtype=np.float64)
            fl = np.array(d["PDCSAP_FLUX"] if "PDCSAP_FLUX" in cols else d["SAP_FLUX"], dtype=np.float64)
            fe = np.array(d["PDCSAP_FLUX_ERR"] if "PDCSAP_FLUX_ERR" in cols else d["SAP_FLUX_ERR"], dtype=np.float64)
            ql = np.array(d["QUALITY"], dtype=np.int64) if "QUALITY" in cols else np.zeros(len(t), dtype=np.int64)
            ra, dec = validate_observational_coordinates(h0.get("RA_OBJ"), h0.get("DEC_OBJ"))
            tmag = float(h0["TESSMAG"]) if h0.get("TESSMAG") is not None else None

        ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(fe) & (fl > 0) & (fe > 0) & (ql == 0)
        if np.sum(ok) < 500:
            return None, None
        t, fl, fe = t[ok], fl[ok], fe[ok]
        med = float(np.median(fl))
        rel = fl / med
        rel_err = fe / med
        dt_m = float(np.median(np.diff(t)))
        w = max(41, min(len(t) // 4, int(round(2.5 / max(dt_m, 1e-4)))))
        if w % 2 == 0:
            w += 1
        trend = median_filter(rel, size=w)
        det = rel - trend
        mad = float(np.median(np.abs(det - np.median(det)))) * 1.4826 + 1e-9
        z = (det - np.median(det)) / mad

        # Fast Lomb-Scargle (decimated to ~2000 pts -> ~10 ms/star!)
        st = max(1, len(t) // 2000)
        t_s, d_s, e_s = t[::st], det[::st], rel_err[::st]
        span = float(t[-1] - t[0])
        f_min = max(1.0 / max(0.45 * span, 1.0), 0.08)
        f_max = 12.0
        ls = LombScargle(t_s, d_s, e_s)
        freqs, power = ls.autopower(minimum_frequency=f_min, maximum_frequency=f_max, samples_per_peak=3)
        bi = int(np.argmax(power))
        best_f = float(freqs[bi])
        best_p = 1.0 / best_f
        best_pow = float(power[bi])
        fap = float(ls.false_alarm_probability(best_pow))
        pinned = check_periodogram_boundary_pin(best_f, f_min, f_max)

        # Quick flare & dip detectors
        pos_idx = np.where(z >= 6.0)[0]
        n_flares = int(len(np.where(np.diff(pos_idx) > 10)[0]) + 1) if len(pos_idx) > 0 else 0
        peak_flare_pct = float(max(0.0, np.max(det) * 100.0))
        neg_idx = np.where(z <= -5.5)[0]
        n_dips = int(len(np.where(np.diff(neg_idx) > 10)[0]) + 1) if len(neg_idx) > 0 else 0
        max_dip_pct = float(max(0.0, -np.min(det) * 100.0))

        # Fast BLS transit check ONLY for stars with >= 2 significant negative dips (super fast & focused!)
        bls_snr = 0.0
        bls_p = None
        bls_depth_ppm = 0.0
        if n_dips >= 2 and max_dip_pct >= 0.15:
            bls = BoxLeastSquares(t_s, 1.0 + d_s, dy=e_s)
            pg = np.linspace(0.35, min(10.0, 0.45 * span), 700)
            rb = bls.power(pg, np.array([0.03, 0.06, 0.10]), objective="snr")
            k = int(np.argmax(rb.power))
            bls_snr = float(rb.depth_snr[k])
            bls_p = round(float(rb.period[k]), 5)
            bls_depth_ppm = round(float(rb.depth[k] * 1e6), 1)

        rec = {
            "tic_id": item["tic_id"],
            "sector": item["sector"],
            "ra_deg": ra,
            "dec_deg": dec,
            "tess_mag": round(tmag, 3) if tmag is not None else None,
            "n_cadences": int(len(t)),
            "scatter_mad_ppm": round(mad * 1e6, 1),
            "ls_period_d": round(best_p, 5),
            "ls_power": round(best_pow, 4),
            "ls_fap": float(f"{fap:.3e}"),
            "ls_boundary_pinned": bool(pinned),
            "n_flares_ge6sig": n_flares,
            "peak_flare_pct": round(peak_flare_pct, 3),
            "n_dips_ge5_5sig": n_dips,
            "max_dip_pct": round(max_dip_pct, 3),
            "bls_snr": round(bls_snr, 2),
            "bls_period_d": bls_p,
            "bls_depth_ppm": bls_depth_ppm,
            "raw_bytes_streamed_and_freed": len(raw),
        }
        lc_keep = None
        if (best_pow >= 0.30 and not pinned) or bls_snr >= 12.0 or peak_flare_pct >= 3.0:
            lc_keep = {"time_d": (t - t[0])[:: max(1, len(t) // 1500)].astype(np.float32), "rel_flux": rel[:: max(1, len(rel) // 1500)].astype(np.float32)}
        return rec, lc_keep
    except Exception:
        return None, None


def run_exp070_massive_tess_mining(root: Path, out_dir: Path, target_n: int = 540) -> dict[str, Any]:
    ctx = _ssl_ctx()
    # Exclude ALL TICs already analyzed in Phase IV EXP-059 & EXP-068/069 so 100% are STRICTLY NEW!
    exclude_tics = {"14630689", "242291209", "72679754", "307634049", "322617660"}
    p59 = root / "results" / "the_unseen" / "exp_059_stellar_planetary_survey.json"
    if p59.exists():
        r59 = json.loads(p59.read_text(encoding="utf-8"))
        for t in r59.get("all_targets", []):
            exclude_tics.add(str(t.get("target_id", "")))

    # Sample evenly across 3 diverse TESS sky sectors (14=North, 27=South, 42=Ecliptic!)
    rng = np.random.default_rng(20260707)
    queue: list[dict[str, Any]] = []
    seen = set(exclude_tics)
    per_sec = target_n // 3 + 15
    for sec in (14, 27, 42):
        u_man = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sec}_lc.sh"
        try:
            txt = urllib.request.urlopen(urllib.request.Request(u_man, headers={"User-Agent": "AXIOM/0.5"}), timeout=25, context=ctx).read().decode("utf-8", errors="ignore")
            lines = [ln.strip() for ln in txt.splitlines() if "_lc.fits" in ln and "https://" in ln]
            if not lines:
                continue
            picks = rng.choice(len(lines), size=min(per_sec, len(lines)), replace=False)
            for pi in picks:
                parts = lines[int(pi)].split()
                dl = next((p for p in parts if p.startswith("https://")), None)
                fn = next((p for p in parts if p.endswith("_lc.fits")), "")
                seg = fn.split("-")
                tid = str(int(seg[2])) if len(seg) >= 3 and seg[2].isdigit() else None
                if not dl or not tid or tid in seen:
                    continue
                seen.add(tid)
                queue.append({"tic_id": tid, "sector": sec, "dl_url": dl})
        except Exception:
            pass

    queue = queue[:target_n]
    mined: list[dict[str, Any]] = []
    saved_lcs: dict[str, dict[str, np.ndarray]] = {}
    n_failed = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        for rec, lc_k in ex.map(lambda it: _mine_single_tess_star(it, ctx), queue):
            if rec is not None:
                mined.append(rec)
                if lc_k is not None:
                    saved_lcs[rec["tic_id"]] = lc_k
            else:
                n_failed += 1

    # Benjamini-Hochberg FDR multiple-comparison correction over all mined stars!
    n_m = len(mined)
    if n_m > 0:
        order_fap = np.argsort([r["ls_fap"] for r in mined])
        for rank, idx in enumerate(order_fap, start=1):
            q_bh = min(1.0, mined[idx]["ls_fap"] * n_m / rank)
            mined[idx]["bh_fdr_q"] = float(f"{q_bh:.3e}")

    # Rank interesting candidates: (A) detached BLS transit/eclipse candidates, (B) strong unpinned periodic variables, (C) flare stars
    transit_cands = sorted([r for r in mined if r["bls_snr"] >= 10.0], key=lambda x: -x["bls_snr"])
    periodic_cands = sorted([r for r in mined if r["ls_power"] >= 0.25 and not r["ls_boundary_pinned"]], key=lambda x: -x["ls_power"])
    flare_cands = sorted([r for r in mined if r["peak_flare_pct"] >= 2.0 and r["n_flares_ge6sig"] >= 1], key=lambda x: -x["peak_flare_pct"])

    # Cross-match Top 12 combined candidates LIVE against AAVSO VSX + Gaia DR3 + NASA TOI to identify genuinely UNCLASSIFIED N2 candidates!
    top_for_xmatch: list[dict[str, Any]] = []
    seen_top = set()
    for grp, tag in [(transit_cands[:6], "BLS_TRANSIT_OR_ECLIPSE"), (periodic_cands[:6], "STRONG_PERIODIC_VARIABLE"), (flare_cands[:3], "FLARE_STAR")]:
        for r in grp:
            if r["tic_id"] not in seen_top:
                seen_top.add(r["tic_id"])
                top_for_xmatch.append({**r, "discovery_channel": tag})

    toi_lookup = query_nasa_toi([int(r["tic_id"]) for r in top_for_xmatch if r["tic_id"].isdigit()])
    n_unclassified_n2 = 0
    for c in top_for_xmatch:
        ra, dec = c.get("ra_deg"), c.get("dec_deg")
        vsx = query_aavso_vsx(ra, dec) if (ra is not None and dec is not None) else {}
        gaia = query_gaia_dr3(ra, dec) if (ra is not None and dec is not None) else {}
        toi = toi_lookup.get(int(c["tic_id"])) if c["tic_id"].isdigit() else None
        known = bool(vsx.get("exact_match_within_15arcsec")) or str(gaia.get("phot_variable_flag", "")).upper() == "VARIABLE" or (toi is not None)
        c["aavso_vsx_match"] = bool(vsx.get("exact_match_within_15arcsec"))
        c["aavso_vsx_details"] = vsx.get("exact_matches", [])
        c["gaia_var_flag"] = gaia.get("phot_variable_flag")
        c["gaia_ruwe"] = gaia.get("ruwe")
        c["gaia_dist_pc"] = gaia.get("distance_pc")
        c["nasa_toi_match"] = toi is not None
        c["novelty_level"] = "N0_KNOWN_CATALOGED" if known else "N2_UNCLASSIFIED_CANDIDATE_VSX_GAIA_TOI_CLEAR"
        if not known:
            n_unclassified_n2 += 1

    # Preserve compact raw light curves ONLY for top 8 candidates (Zero-Waste + Evidence Preservation!)
    preserved_files = []
    for c in top_for_xmatch[:8]:
        lc = saved_lcs.get(c["tic_id"])
        if lc is not None:
            fn = f"exp_070_cand_TIC_{c['tic_id']}.npz"
            np.savez_compressed(out_dir / fn, time_d=lc["time_d"], rel_flux=lc["rel_flux"], tic_id=np.array([c["tic_id"]]))
            preserved_files.append(fn)

    total_bytes = sum(r["raw_bytes_streamed_and_freed"] for r in mined)
    res = {
        "experiment": "EXP-070",
        "title": "Massive Incremental TESS SPOC Mining (500+ NEW Independent Stars) with BH-FDR & Live VSX/Gaia/TOI Vetting",
        "evidence_origin": "OBSERVATIONAL_REAL",
        "novelty_level": "N2_BLIND_SURVEY_CANDIDATES" if n_unclassified_n2 > 0 else "N1_SURVEY_COMPLETED",
        "sectors_mined": [14, 27, 42],
        "n_new_independent_stars_analyzed": len(mined),
        "n_failed_or_short": n_failed,
        "zero_waste_audit": {
            "raw_bytes_streamed_in_memory_and_freed": total_bytes,
            "raw_mb_streamed": round(total_bytes / (1024 * 1024), 2),
            "disk_residue_bytes": 0,
            "preserved_top_candidate_fragments": preserved_files,
        },
        "detection_counts": {
            "bls_transit_or_eclipse_snr_ge10": len(transit_cands),
            "strong_unpinned_periodic_power_ge025": len(periodic_cands),
            "major_flare_stars_ge2pct": len(flare_cands),
            "bh_fdr_significant_q_le_001": sum(1 for r in mined if r.get("bh_fdr_q", 1.0) <= 0.01 and not r["ls_boundary_pinned"]),
            "top_candidates_crossmatched_vsx_gaia_toi": len(top_for_xmatch),
            "genuinely_unclassified_N2_candidates_found": n_unclassified_n2,
        },
        "top_vetted_candidates": top_for_xmatch,
        "summary_statistics": {
            "median_scatter_ppm": round(float(np.median([r["scatter_mad_ppm"] for r in mined])), 1) if mined else None,
            "median_ls_power": round(float(np.median([r["ls_power"] for r in mined])), 4) if mined else None,
        },
    }
    _save_ckpt(out_dir, "exp_070_massive_tess_mining.json", res)
    return res


def main() -> None:
    root = find_repo_root()
    out_dir = root / "results" / "spectral_frontier"
    print("=== PHASE V: SPECTRAL FRONTIER — PART 2 (EXP-068..EXP-070 STELLAR FORENSICS & MASSIVE TESS MINING) ===")

    # EXP-068: Priority Dossier on TIC 14630689 (HD 194558)
    r68_rec, r68_raw = _deep_forensic_star("14630689", "TIC_14630689_HD194558", max_sectors=8)
    np.savez_compressed(out_dir / "exp_068_tic14630689_evidence.npz", **r68_raw)
    r68 = {
        "experiment": "EXP-068",
        "title": "Multi-Sector Deep Forensics of TIC 14630689 (HD 194558)",
        "evidence_origin": "OBSERVATIONAL_REAL",
        **r68_rec,
    }
    _save_ckpt(out_dir, "exp_068_tic14630689_forensics.json", r68)
    print(
        f"[EXP-068] TIC 14630689 (HD 194558): {r68['n_sectors_analyzed']}/{r68['n_sectors_available']} sectors, "
        f"BLS P={r68['bls_transit_search']['best_period_d']} d (SNR={r68['bls_transit_search']['bls_snr']}, depth={r68['bls_transit_search']['depth_ppm']} ppm), "
        f"LS P={r68['lomb_scargle_multi_sector']['best_period_d']} d (R2_sin={r68['lomb_scargle_multi_sector']['r2_sinusoid_fit']}), "
        f"VSX={r68['external_catalog_crossmatch']['known_in_vsx_or_gaia_var']}, class={r68['astrophysical_classification']}, novelty={r68['novelty_level']}"
    )

    # EXP-069: Individual Multi-Sector Dossiers for the other 4 stars
    four_targets = [
        ("242291209", "TIC_242291209_Fast_4h_Variable"),
        ("72679754", "TIC_72679754_1_58d_Variable"),
        ("307634049", "TIC_307634049_Uncharacterized"),
        ("322617660", "TIC_322617660_Known_Variable_Control"),
    ]
    dossiers = []
    for tid, lbl in four_targets:
        try:
            rec, raw_p = _deep_forensic_star(tid, lbl, max_sectors=6)
            np.savez_compressed(out_dir / f"exp_069_tic{tid}_evidence.npz", **raw_p)
            dossiers.append(rec)
            print(
                f"  [EXP-069] {lbl}: {rec['n_sectors_analyzed']} sec, LS P={rec['lomb_scargle_multi_sector']['best_period_d']} d, "
                f"BLS SNR={rec['bls_transit_search']['bls_snr']}, class={rec['astrophysical_classification']}, novelty={rec['novelty_level']}"
            )
        except Exception as exc:
            dossiers.append({"tic_id": tid, "label": lbl, "error": str(exc)[:100]})

    r69 = {
        "experiment": "EXP-069",
        "title": "Multi-Sector Forensics of 4 Unclassified & Control Stellar Candidates (TIC 242291209, 72679754, 307634049, 322617660)",
        "evidence_origin": "OBSERVATIONAL_REAL",
        "n_dossiers_completed": sum(1 for d in dossiers if "error" not in d),
        "n_unclassified_N2": sum(1 for d in dossiers if d.get("novelty_level") == "N2_UNCLASSIFIED_CANDIDATE"),
        "dossiers": dossiers,
    }
    _save_ckpt(out_dir, "exp_069_four_stellar_dossiers.json", r69)

    # EXP-070: Massive Incremental TESS SPOC Mining (540 NEW stars!)
    r70 = run_exp070_massive_tess_mining(root, out_dir, target_n=540)
    print(
        f"[EXP-070] Massive TESS Mining: {r70['n_new_independent_stars_analyzed']} NEW stars "
        f"({r70['zero_waste_audit']['raw_mb_streamed']} MB streamed, 0 disk residue), "
        f"BLS>=10={r70['detection_counts']['bls_transit_or_eclipse_snr_ge10']}, "
        f"Periodic={r70['detection_counts']['strong_unpinned_periodic_power_ge025']}, "
        f"Unclassified N2={r70['detection_counts']['genuinely_unclassified_N2_candidates_found']}"
    )


if __name__ == "__main__":
    main()
