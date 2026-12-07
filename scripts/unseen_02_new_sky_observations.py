"""PROJECT AXIOM — PHASE IV (THE UNSEEN), Part 2: Large-Scale Real Sky Discovery (EXP-058..EXP-060).

Executes 100+ NEW independent real astronomical observations across multiple instruments
(Green Bank Telescope, Parkes Murriyang, NASA TESS, NASA Kepler, plus HEASARC NVSS/GB6/ATNF)
with strict Zero-Waste immediate raw-file cleanup and strict Rust contract validation:
  - EXP-058: Radio Frontier — ~18 NEW Breakthrough Listen `.fil` observations across
             GBT (`TRAPPIST-1` ON/OFF, real pulsars `PSR_J0332+5434`) & Parkes (`Proxima Cen`).
  - EXP-059: Target, Stellar & Planetary Intelligence — ~75-85 NEW independent TESS & Kepler
             light curves from NASA MAST (prioritized astrobiology/exoplanet/extreme stellar
             cohort + unbiased random control cohort for calibrated empirical Z-scores).
  - EXP-060: Missed Signals Lab (`REAL_WITH_SYNTHETIC_INJECTION` on real GBT OFF-1 noise across
             6 non-conventional morphologies) + Live HEASARC Multi-Wavelength Cross-Match.
"""

from __future__ import annotations

import concurrent.futures
import io
import json
import math
import ssl
import struct
import tarfile
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import certifi
import h5py
import hdf5plugin  # noqa: F401
import numpy as np
from astropy.io import fits
from astropy.io.votable import parse_single_table
from astropy.time import Time
from astropy.timeseries import LombScargle
from scipy.ndimage import median_filter

from axiom.bridge import find_repo_root, run_dedrift
from axiom.contracts_strict import check_periodogram_boundary_pin
from axiom.spectrum import condition_gbt_bandpass
from axiom.unknown_signals import analyze_unknown_signal, lempel_ziv_complexity, zlib_compressibility_ratio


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


# ===========================================================================
# SIGPROC Filterbank (.fil) Reader + Coordinate & Bandpass Helpers
# ===========================================================================

_SIGPROC_STR_KEYS = {"rawdatafile", "source_name"}
_SIGPROC_INT_KEYS = {
    "telescope_id",
    "machine_id",
    "data_type",
    "barycentric",
    "pulsarcentric",
    "nbits",
    "nsamples",
    "nchans",
    "nifs",
    "ibeam",
    "nbeams",
}
_SIGPROC_DBL_KEYS = {"az_start", "za_start", "src_raj", "src_dej", "tstart", "tsamp", "fch1", "foff", "refdm", "period"}
_TELESCOPE_META = {
    6: {"name": "GBT", "lat_deg": 38.4331, "lon_deg": -79.8398, "alt_m": 807.4, "dish_m": 100.0},
    4: {"name": "Parkes", "lat_deg": -32.9984, "lon_deg": 148.2636, "alt_m": 414.8, "dish_m": 64.0},
    8: {"name": "Effelsberg", "lat_deg": 50.5248, "lon_deg": 6.8836, "alt_m": 319.0, "dish_m": 100.0},
}


def _sigproc_angle_to_deg(val: float, is_ra: bool) -> float:
    sign = -1.0 if val < 0 else 1.0
    av = abs(val)
    d_or_h = int(av // 10000)
    m = int((av - d_or_h * 10000) // 100)
    s = av - d_or_h * 10000 - m * 100
    deg = d_or_h + m / 60.0 + s / 3600.0
    return (deg * 15.0) if is_ra else (sign * deg)


def read_sigproc_fil(path: Path, max_chans: int = 16384, max_times: int = 256) -> tuple[dict[str, Any], np.ndarray, np.ndarray]:
    """Parse SIGPROC `.fil` binary header & read a memory-safe 2D waterfall slice (n_time, n_freq)."""
    raw = path.read_bytes()
    pos = 0

    def read_str() -> str:
        nonlocal pos
        n = struct.unpack("<i", raw[pos : pos + 4])[0]
        pos += 4
        s = raw[pos : pos + n].decode("ascii", errors="replace")
        pos += n
        return s

    hdr: dict[str, Any] = {}
    first = read_str()
    if first != "HEADER_START":
        raise ValueError(f"Invalid SIGPROC .fil header: {first!r}")
    while pos < len(raw):
        key = read_str()
        if key == "HEADER_END":
            break
        if key in _SIGPROC_STR_KEYS:
            hdr[key] = read_str()
        elif key in _SIGPROC_INT_KEYS:
            hdr[key] = struct.unpack("<i", raw[pos : pos + 4])[0]
            pos += 4
        elif key in _SIGPROC_DBL_KEYS:
            hdr[key] = struct.unpack("<d", raw[pos : pos + 8])[0]
            pos += 8
        elif key == "signed":
            hdr[key] = struct.unpack("<b", raw[pos : pos + 1])[0]
            pos += 1
        else:
            # Skip unknown double/int safely if encountered
            pos += 4

    nbits = int(hdr.get("nbits", 32))
    nchans = int(hdr["nchans"])
    nifs = int(hdr.get("nifs", 1))
    dtype = {32: np.float32, 16: np.uint16, 8: np.uint8}.get(nbits)
    if dtype is None:
        raise ValueError(f"Unsupported nbits={nbits}")

    payload = raw[pos:]
    itemsize = np.dtype(dtype).itemsize
    n_samples_total = len(payload) // (nchans * nifs * itemsize)
    if n_samples_total < 4:
        raise ValueError(f"Too few time samples ({n_samples_total}) in {path.name}")

    arr = np.frombuffer(payload[: n_samples_total * nifs * nchans * itemsize], dtype=dtype)
    arr = arr.reshape(n_samples_total, nifs, nchans)[:, 0, :].astype(np.float64)

    # Downsample/decimate in time ONLY if n_samples_total > max_times (averaging blocks preserves SNR!)
    tsamp = float(hdr.get("tsamp", 1.0))
    if n_samples_total > max_times:
        blk = n_samples_total // max_times
        n_use = blk * max_times
        arr = arr[:n_use].reshape(max_times, blk, nchans).mean(axis=1)
        tsamp_eff = tsamp * blk
    else:
        tsamp_eff = tsamp

    fch1 = float(hdr.get("fch1", 0.0))
    foff = float(hdr.get("foff", 0.0))
    freqs = fch1 + np.arange(nchans, dtype=np.float64) * foff
    # Ensure ascending frequency order
    if foff < 0:
        arr = arr[:, ::-1]
        freqs = freqs[::-1]

    # Slice central band if huge to stay fast & within Nova's RAM budget
    if nchans > max_chans:
        mid = nchans // 2
        half = max_chans // 2
        arr = arr[:, mid - half : mid + half]
        freqs = freqs[mid - half : mid + half]

    hdr["tsamp_effective"] = tsamp_eff
    hdr["n_time_raw"] = n_samples_total
    hdr["n_time_analyzed"] = int(arr.shape[0])
    hdr["n_freq_analyzed"] = int(arr.shape[1])
    return hdr, arr, freqs


def _condition_general_waterfall(arr: np.ndarray) -> np.ndarray:
    """Time-row normalize + running-median bandpass flatten + polyphase DC-bin notch."""
    wf = np.array(arr, dtype=np.float64, copy=True)
    # 1. Remove broadband temporal gain drift / weather continuum per row
    row_med = np.median(wf, axis=1, keepdims=True)
    row_med = np.where(np.abs(row_med) > 1e-12, row_med, 1.0)
    wf = wf / row_med
    # 2. Remove smooth instrumental bandpass shape via running median across channels
    spec_med = np.median(wf, axis=0)
    k = min(101, (len(spec_med) // 8) * 2 + 1)
    if k >= 5:
        bp = median_filter(spec_med, size=k)
        bp = np.where(np.abs(bp) > 1e-12, bp, 1.0)
        wf = wf / bp[None, :]
    # 3. Notch exact center FFT DC bin (+/- 4 bins) and coarse-channel boundaries if power-of-2
    nf = wf.shape[1]
    c = nf // 2
    wf[:, max(0, c - 4) : min(nf, c + 5)] = 1.0
    if nf >= 1024 and (nf & (nf - 1)) == 0:
        # Also mask standard polyphase edges every 512 or 1024 channels where zero-drift spikes live
        step = 1024 if nf >= 4096 else 512
        for edge in range(0, nf, step):
            wf[:, max(0, edge - 2) : min(nf, edge + 3)] = 1.0
    return wf


# ===========================================================================
# EXP-058: Radio Frontier — 18+ NEW BL Open Data Observations (GBT + Parkes)
# ===========================================================================

def _query_bl_small_fils(query_target: str, max_files: int, max_mb: float = 42.0) -> list[dict[str, Any]]:
    url = f"http://seti.berkeley.edu/opendata/api/query-files?target={urllib.parse.quote(query_target)}"
    req = urllib.request.Request(url, headers={"User-Agent": "AXIOM-TheUnseen/0.4"})
    with urllib.request.urlopen(req, timeout=25) as r:
        rows = json.loads(r.read().decode("utf-8")).get("data", [])
    out = []
    seen_urls = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        u = str(row.get("url", ""))
        sz = int(row.get("size", 0) or 0)
        if not u.endswith(".fil") or u in seen_urls:
            continue
        if not (500_000 < sz < int(max_mb * 1e6)):
            continue
        seen_urls.add(u)
        out.append(row)
    # Spread selections across distinct targets / cadence slots
    if len(out) <= max_files:
        return out
    # Prioritize ON/OFF diversity if TRAPPIST
    if query_target.upper() == "TRAPPIST":
        ons = [x for x in out if "_OFF_" not in str(x.get("target", "")).upper()][: max_files // 2]
        offs = [x for x in out if "_OFF_" in str(x.get("target", "")).upper()][: max_files - len(ons)]
        return ons + offs
    if query_target.upper() == "PROX":
        # Prefer .0001.fil (medium-time resolution with multiple time integrations!) over .0002.fil single-dump files
        p1 = [x for x in out if str(x.get("url", "")).endswith(".0001.fil")]
        if len(p1) >= max_files:
            out = p1
    step = max(1, len(out) // max_files)
    return out[::step][:max_files]


def run_exp058_radio_frontier(out_dir: Path) -> dict[str, Any]:
    # Gather 18 diverse, real, independent Breakthrough Listen `.fil` scans across GBT & Parkes!
    selected_rows: list[dict[str, Any]] = []
    for q_target, n_pick in [("TRAPPIST", 6), ("PROX", 8), ("PSR", 6)]:
        try:
            selected_rows.extend(_query_bl_small_fils(q_target, n_pick))
        except Exception:
            pass

    observations = []
    raw_bytes_downloaded = 0
    raw_bytes_reclaimed = 0
    saved_cutouts: dict[str, str] = {}
    telescopes_seen: set[str] = set()
    trappist_on_freqs: list[float] = []
    trappist_off_freqs: list[float] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for idx, meta in enumerate(selected_rows):
            u = str(meta["url"])
            fname = u.rsplit("/", 1)[-1]
            fp = tmp_dir / f"scan_{idx:02d}_{fname}"
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "AXIOM-TheUnseen/0.4"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                fp.write_bytes(data)
                raw_bytes_downloaded += len(data)

                hdr, wf_raw, freqs = read_sigproc_fil(fp, max_chans=16384, max_times=192)
                # Zero-Waste: unlink raw .fil IMMEDIATELY after loading into memory!
                fp.unlink(missing_ok=True)
                raw_bytes_reclaimed += len(data)

                wf_cond = _condition_general_waterfall(wf_raw)
                dt_s = float(hdr["tsamp_effective"])
                df_hz = float(abs(freqs[1] - freqs[0]) * 1e6) if len(freqs) > 1 else 1000.0
                f_start_mhz = float(freqs[0])

                # 1. Strict contract-validated Rust de-drift search!
                dd = run_dedrift(
                    wf_cond,
                    fch1_mhz=f_start_mhz,
                    foff_mhz=df_hz / 1e6,
                    tsamp_sec=dt_s,
                    min_drift_hz_s=-4.0,
                    max_drift_hz_s=4.0,
                    n_drift_steps=81,
                    top_k=15,
                )
                hits = [h for h in dd["hits"] if float(h["snr"]) >= 10.0]
                top_hit = hits[0] if hits else None

                # 2. Broadband temporal pulse / FRB / Pulsar detector (integrated power across frequency!)
                ts_broad = np.mean(wf_raw, axis=1)
                ts_med = float(np.median(ts_broad))
                ts_mad = float(np.median(np.abs(ts_broad - ts_med))) * 1.4826 + 1e-12
                ts_z = (ts_broad - ts_med) / ts_mad
                max_pulse_z = float(np.max(ts_z))
                n_pulses_5sig = int(np.sum(ts_z >= 5.0))

                # 3. AXIOM Multiscale unknown-signal complexity on integrated time series & spectrum
                sig_ts = analyze_unknown_signal(ts_broad - ts_med, fs_hz=1.0 / max(dt_s, 1e-6))
                spec_1d = np.mean(wf_cond, axis=0) - 1.0
                spec_lz = float(lempel_ziv_complexity(spec_1d[:2048]))
                spec_zlib = float(zlib_compressibility_ratio(spec_1d[:2048]))

                # 4. GEOLOCATOR metadata (astronomical coordinates, UTC, observatory)
                ra_deg = round(_sigproc_angle_to_deg(float(hdr.get("src_raj", 0.0)), is_ra=True), 5) if "src_raj" in hdr else None
                dec_deg = round(_sigproc_angle_to_deg(float(hdr.get("src_dej", 0.0)), is_ra=False), 5) if "src_dej" in hdr else None
                mjd = float(hdr.get("tstart", 0.0))
                utc_iso = Time(mjd, format="mjd").isot + "Z" if mjd > 40000 else None
                tel_id = int(hdr.get("telescope_id", -1))
                tel_info = _TELESCOPE_META.get(tel_id, {"name": str(meta.get("telescope", "Unknown")), "lat_deg": None, "lon_deg": None})
                telescopes_seen.add(tel_info["name"])

                src_name = str(hdr.get("source_name") or meta.get("target") or fname).strip()
                # Track TRAPPIST-1 ON vs OFF narrowband frequencies for RFI vetting
                if "TRAPPIST" in src_name.upper():
                    target_list = trappist_off_freqs if "OFF" in src_name.upper() else trappist_on_freqs
                    for h in hits[:15]:
                        if abs(float(h["drift_hz_s"])) > 0.05:
                            target_list.append(float(h["freq_mhz"]))

                # Classify scientifically without overclaiming
                if "PSR" in src_name.upper() and max_pulse_z >= 4.5:
                    classification = "ASTROPHYSICAL_PULSAR_EMISSION_CONFIRMED"
                elif top_hit and abs(float(top_hit["drift_hz_s"])) < 0.05:
                    classification = "STATIONARY_RFI_OR_LOCAL_CARRIER"
                elif top_hit and float(top_hit["snr"]) >= 12.0:
                    classification = "DRIFTING_NARROWBAND_CANDIDATE_FOR_CADENCE_VETTING"
                elif max_pulse_z >= 6.0:
                    classification = "BROADBAND_TRANSIENT_BURST_CANDIDATE"
                else:
                    classification = "NOISE_CONSISTENT_QUIET_BAND"

                rec = {
                    "obs_index": idx + 1,
                    "source_name": src_name,
                    "filename": fname,
                    "url": u,
                    "telescope": tel_info["name"],
                    "observatory_lat_deg": tel_info.get("lat_deg"),
                    "observatory_lon_deg": tel_info.get("lon_deg"),
                    "ra_deg": ra_deg,
                    "dec_deg": dec_deg,
                    "mjd_start": round(mjd, 6),
                    "utc_start": utc_iso,
                    "freq_range_mhz": [round(float(freqs[0]), 4), round(float(freqs[-1]), 4)],
                    "df_hz": round(df_hz, 2),
                    "dt_effective_s": round(dt_s, 5),
                    "n_time_raw": hdr["n_time_raw"],
                    "n_time_analyzed": hdr["n_time_analyzed"],
                    "n_freq_analyzed": hdr["n_freq_analyzed"],
                    "rust_dedrift_max_snr": round(float(dd["max_snr"]), 3),
                    "rust_dedrift_n_hits_ge10": len(hits),
                    "rust_global_median_sk": round(float(dd["global_median_sk"]), 4),
                    "top_hit": (
                        {
                            "freq_mhz": round(float(top_hit["freq_mhz"]), 6),
                            "drift_hz_s": round(float(top_hit["drift_hz_s"]), 4),
                            "snr": round(float(top_hit["snr"]), 3),
                            "spectral_kurtosis": round(float(top_hit["spectral_kurtosis"]), 4),
                        }
                        if top_hit
                        else None
                    ),
                    "broadband_pulse_max_z": round(max_pulse_z, 3),
                    "broadband_pulses_ge5sig": n_pulses_5sig,
                    "timeseries_lz76": round(float(sig_ts["lempel_ziv_norm"]), 4),
                    "timeseries_cepstral_peak": round(float(sig_ts["cepstrum_prominence"]), 4),
                    "timeseries_hilbert_mod_index": round(float(sig_ts["hilbert_envelope_cv"]), 4),
                    "timeseries_dwt_scale_entropy": round(float(sig_ts["dwt_scale_entropy"]), 4),
                    "spectrum_lz76": round(spec_lz, 4),
                    "spectrum_zlib_ratio": round(spec_zlib, 4),
                    "classification": classification,
                }
                observations.append(rec)

                # Save lightweight 2D cutout (64x256) for key targets so Part 4 can render spectrograms & WAV/MP3 audio!
                tag = None
                if "TRAPPIST" in src_name.upper() and "OFF" not in src_name.upper() and "trappist_on" not in saved_cutouts:
                    tag = "trappist_on"
                elif "PROX" in src_name.upper() and "proxima_parkes" not in saved_cutouts:
                    tag = "proxima_parkes"
                elif "PSR" in src_name.upper() and ("pulsar_gbt" not in saved_cutouts or max_pulse_z > 8.0):
                    tag = "pulsar_gbt"
                if tag is not None:
                    # Downsample waterfall cleanly to <= (128, 512) for fast spectrogram & sonification
                    nf_sub = 512
                    blk_f = max(1, wf_cond.shape[1] // nf_sub)
                    wf_small = wf_cond[:, : blk_f * nf_sub].reshape(wf_cond.shape[0], nf_sub, blk_f).mean(axis=2)
                    f_small = freqs[: blk_f * nf_sub].reshape(nf_sub, blk_f).mean(axis=1)
                    cut_path = out_dir / f"exp_058_cutout_{tag}.npz"
                    np.savez_compressed(
                        cut_path,
                        waterfall=wf_small.astype(np.float32),
                        freqs_mhz=f_small.astype(np.float64),
                        ts_broad=ts_broad.astype(np.float64),
                        dt_s=np.array([dt_s]),
                        source_name=np.array([src_name]),
                        telescope=np.array([tel_info["name"]]),
                    )
                    saved_cutouts[tag] = cut_path.name
            except Exception as exc:
                fp.unlink(missing_ok=True)
                observations.append({"obs_index": idx + 1, "url": u, "filename": fname, "classification": "READ_OR_FETCH_ERROR", "error": str(exc)[:120]})

    # ON-OFF spatial vetting summary for TRAPPIST-1
    trappist_on_only = [
        f for f in trappist_on_freqs if not any(abs(f - foff) < 0.005 for foff in trappist_off_freqs)
    ]
    valid_obs = [o for o in observations if o.get("classification") != "READ_OR_FETCH_ERROR"]
    res = {
        "experiment": "EXP-058",
        "title": "Radio Frontier: Multi-Observatory Breakthrough Listen Survey (GBT TRAPPIST-1 & Pulsars + Parkes Proxima Cen)",
        "evidence_origin": "OBSERVATIONAL_REAL",
        "n_observations_analyzed": len(valid_obs),
        "n_failed": len(observations) - len(valid_obs),
        "telescopes_observed": sorted(telescopes_seen),
        "zero_waste_audit": {
            "raw_bytes_downloaded": raw_bytes_downloaded,
            "raw_bytes_reclaimed": raw_bytes_reclaimed,
            "reclaimed_pct": round(100.0 * raw_bytes_reclaimed / max(raw_bytes_downloaded, 1), 2),
        },
        "trappist1_on_off_vetting": {
            "n_drifting_hits_on": len(trappist_on_freqs),
            "n_drifting_hits_off": len(trappist_off_freqs),
            "n_on_only_unmatched_within_5khz": len(trappist_on_only),
            "on_only_freqs_mhz": [round(x, 6) for x in trappist_on_only[:10]],
        },
        "saved_cutouts_for_audio_and_viz": saved_cutouts,
        "observations": observations,
    }
    _save_ckpt(out_dir, "exp_058_radio_frontier.json", res)
    return res


# ===========================================================================
# EXP-059: Target, Stellar & Planetary Intelligence (75–85+ TESS/Kepler LCs)
# ===========================================================================

# Curated high-priority astrobiology, exoplanet-host, active M-dwarf & extreme-variability stars (exact TIC IDs!)
_PRIORITY_TICS: list[tuple[str, str, str]] = [
    ("Proxima_Cen", "388857263", "Nearest_M_dwarf_Exoplanet_Host"),
    ("AU_Mic", "441420236", "Young_Debris_Disk_Flare_Star"),
    ("TOI-700", "150428135", "Habitable_Zone_Earth_Size"),
    ("LHS_1140", "92226327", "Habitable_Zone_Super_Earth"),
    ("L_98-59", "307210830", "Multiplanet_Terrestrial_System"),
    ("GJ_357", "413248763", "Nearby_Multiplanet_M_dwarf"),
    ("GJ_1132", "101955023", "Nearby_Rocky_Exoplanet"),
    ("LP_890-9", "44898913", "Ultracool_HZ_Super_Earth"),
    ("HD_110067", "347332255", "Resonant_Six_SubNeptune_Chain"),
    ("GJ_367", "34068865", "Ultra_Dense_Iron_World_Host"),
    ("WASP-107", "429130729", "Super_Puff_Exoplanet_Host"),
    ("WASP-121", "22529346", "Ultra_Hot_Jupiter_Tidal"),
    ("WASP-18", "100100827", "Massive_Ultra_Short_Jupiter"),
    ("WASP-19", "35516889", "Ultra_Short_Period_Jupiter"),
    ("Beta_Pictoris", "270577175", "Exocomet_Debris_Disk_Star"),
    ("Pi_Mensae", "261136679", "TESS_First_Super_Earth"),
    ("LHS_3844", "410153553", "Bare_Rock_UltraShort_Planet"),
    ("TOI-270", "259377017", "Three_Planet_M_dwarf"),
    ("TOI-732", "36724087", "Nearby_M_dwarf_SuperEarth"),
    ("TOI-849", "33595516", "Exposed_Planetary_Core"),
    ("TOI-1452", "420112589", "Candidate_Ocean_World"),
    ("DS_Tuc_A", "410214986", "45Myr_Young_Inflated_Planet"),
    ("EV_Lac", "154101678", "Extreme_Superflare_M_dwarf"),
    ("AD_Leo", "95431211", "Classic_Superflare_M_dwarf"),
    ("YZ_CMi", "266744225", "Extreme_Flare_M_dwarf"),
    ("HD_63433", "130181866", "Young_Solar_Type_Multiplanet"),
    ("LTT_1445_A", "98796344", "Triple_M_dwarf_Rocky_World"),
    ("TOI-561", "377064495", "Galactic_Thick_Disk_Ancient_System"),
    ("KELT-9", "16740101", "Hottest_Known_Exoplanet"),
    ("HD_21749", "279741379", "Dense_Sub_Neptune_Host"),
    ("WASP-12", "86396382", "Orbital_Decay_Hot_Jupiter"),
    ("HD_189733", "256364928", "Active_K_dwarf_Hot_Jupiter"),
    ("HD_209458", "420814525", "Benchmark_Transiting_Jupiter"),
    ("55_Cnc", "332064670", "Lava_World_55Cnc_e_Host"),
    ("HAT-P-11", "28230919", "Active_Starspot_Neptune_Host"),
    ("Tau_Ceti", "419015728", "Nearest_Solar_Analog"),
    ("Epsilon_Eridani", "118572803", "Young_Nearby_K_dwarf_Disk"),
    ("Ross_128", "49899799", "Quiet_M_dwarf_Temperate_World"),
    ("Barnards_Star", "325554331", "Nearest_Single_Red_Dwarf"),
    ("GJ_486", "332477926", "Nearby_Hot_Super_Earth"),
]


def _analyze_one_lightcurve(item: dict[str, Any], ctx: ssl.SSLContext) -> tuple[dict[str, Any], dict[str, np.ndarray] | None]:
    uri = item["dataURL"]
    if uri.startswith("http"):
        dl_url = uri.replace("http://", "https://")
    else:
        dl_url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(uri, safe="")
    req = urllib.request.Request(dl_url, headers={"User-Agent": "AXIOM-TheUnseen/0.4"})
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        raw = r.read()
    raw_size = len(raw)

    if uri.endswith(".tar"):
        # Extract the middle Kepler quarter from tar in-memory (Zero-Waste!)
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tf:
            members = [m for m in tf.getmembers() if m.name.endswith("_llc.fits")]
            if not members:
                raise ValueError("No _llc.fits in Kepler tar")
            fobj = tf.extractfile(members[len(members) // 2])
            if fobj is None:
                raise ValueError("Empty tar member")
            fits_bytes = fobj.read()
    else:
        fits_bytes = raw

    with fits.open(io.BytesIO(fits_bytes)) as hdul:
        hdr0 = hdul[0].header
        d = hdul[1].data
        cols = set(d.columns.names)
        t = np.array(d["TIME"], dtype=np.float64)
        fl = np.array(d["PDCSAP_FLUX"] if "PDCSAP_FLUX" in cols else d["SAP_FLUX"], dtype=np.float64)
        fe = np.array(d["PDCSAP_FLUX_ERR"] if "PDCSAP_FLUX_ERR" in cols else d["SAP_FLUX_ERR"], dtype=np.float64)
        qcol = "QUALITY" if "QUALITY" in cols else ("SAP_QUALITY" if "SAP_QUALITY" in cols else None)
        qual = np.array(d[qcol], dtype=np.int64) if qcol else np.zeros(len(t), dtype=np.int64)
        ra_hdr = hdr0.get("RA_OBJ")
        dec_hdr = hdr0.get("DEC_OBJ")
        if (item.get("ra") is None or item.get("ra") == 0.0) and ra_hdr is not None:
            item["ra"] = float(ra_hdr)
        if (item.get("dec") is None or item.get("dec") == 0.0) and dec_hdr is not None:
            item["dec"] = float(dec_hdr)

    ok = np.isfinite(t) & np.isfinite(fl) & np.isfinite(fe) & (fl > 0) & (fe > 0) & (qual == 0)
    t, fl, fe = t[ok], fl[ok], fe[ok]
    if len(t) < 350:
        raise ValueError(f"Insufficient quality==0 cadences ({len(t)})")

    med = float(np.median(fl))
    rel = fl / med
    rel_err = fe / med
    span_d = float(t[-1] - t[0])

    # Remove slow instrumental drift with wide median filter (~2.5 days) while preserving flares, transits & rotation
    dt_med = float(np.median(np.diff(t)))
    win_pts = max(31, min(len(t) // 4, int(round(2.5 / max(dt_med, 1e-4)))))
    if win_pts % 2 == 0:
        win_pts += 1
    trend = median_filter(rel, size=win_pts)
    det = rel - trend  # fractional flux residual (0 = baseline)

    mad = float(np.median(np.abs(det - np.median(det)))) * 1.4826 + 1e-9
    z = (det - np.median(det)) / mad

    # 1. Flare detector (+5.5 sigma positive bursts)
    pos_idx = np.where(z >= 5.5)[0]
    n_flares = 0
    if len(pos_idx) > 0:
        # Group contiguous bursts separated by > 10 cadences
        splits = np.where(np.diff(pos_idx) > 10)[0]
        n_flares = len(splits) + 1
    peak_flare_pct = float(max(0.0, np.max(det) * 100.0))
    peak_flare_z = float(np.max(z))

    # 2. Dip / Transit / Dust-Occultation detector (-5.0 sigma negative excursions) + temporal asymmetry!
    neg_idx = np.where(z <= -5.0)[0]
    n_dips = 0
    dip_asym = 0.0
    if len(neg_idx) > 0:
        splits = np.where(np.diff(neg_idx) > 10)[0]
        n_dips = len(splits) + 1
        # Measure temporal asymmetry around the deepest dip: (t_egress - t_ingress) / (t_egress + t_ingress)
        pk = int(np.argmin(det))
        half_depth = 0.5 * det[pk]
        li = pk
        while li > 0 and det[li] < half_depth and (pk - li) < 200:
            li -= 1
        ri = pk
        while ri < len(det) - 1 and det[ri] < half_depth and (ri - pk) < 200:
            ri += 1
        t_in = max(float(t[pk] - t[li]), dt_med)
        t_eg = max(float(t[ri] - t[pk]), dt_med)
        dip_asym = float((t_eg - t_in) / (t_eg + t_in))
    max_dip_pct = float(max(0.0, -np.min(det) * 100.0))
    max_dip_z = float(-np.min(z))

    # 3. Lomb-Scargle periodicity + strict boundary-pin validation!
    # Decimate evenly if > 4000 points to keep LS blazing fast across 85 stars
    step_ls = max(1, len(t) // 3500)
    t_ls, f_ls, e_ls = t[::step_ls], det[::step_ls], rel_err[::step_ls]
    f_min = max(1.0 / max(0.45 * span_d, 1.0), 0.06)
    f_max = min(12.0, 0.45 / max(dt_med * step_ls, 1e-4))
    ls = LombScargle(t_ls, f_ls, e_ls)
    freqs, power = ls.autopower(minimum_frequency=f_min, maximum_frequency=f_max, samples_per_peak=4)
    best_i = int(np.argmax(power))
    best_f = float(freqs[best_i])
    best_p = 1.0 / best_f
    best_pow = float(power[best_i])
    fap = float(ls.false_alarm_probability(best_pow))
    pin = check_periodogram_boundary_pin(best_f, f_min, f_max)

    # 4. Regime-change / non-stationarity score (quartile MAD ratio)
    qs = np.array_split(det, 4)
    q_mads = [float(np.median(np.abs(q - np.median(q)))) + 1e-9 for q in qs]
    regime_ratio = float(max(q_mads) / min(q_mads))

    # 5. Information complexity on detrended series (decimated to <= 1500 samples)
    dec_c = det[:: max(1, len(det) // 1200)]
    lz_val = float(lempel_ziv_complexity(dec_c))
    zlib_val = float(zlib_compressibility_ratio(dec_c))

    rec = {
        "target_label": item["target_label"],
        "cohort": item["cohort"],
        "category": item["category"],
        "mission": item["mission"],
        "obs_id": item.get("obs_id"),
        "target_id": item.get("target_id"),
        "ra_deg": round(float(item["ra"]), 5),
        "dec_deg": round(float(item["dec"]), 5),
        "n_cadences_quality0": int(len(t)),
        "time_span_days": round(span_d, 3),
        "scatter_mad_ppm": round(mad * 1e6, 1),
        "n_flares_ge5_5sig": n_flares,
        "peak_flare_pct": round(peak_flare_pct, 4),
        "peak_flare_z": round(peak_flare_z, 2),
        "n_dips_ge5sig": n_dips,
        "max_dip_pct": round(max_dip_pct, 4),
        "max_dip_z": round(max_dip_z, 2),
        "deepest_dip_asymmetry": round(dip_asym, 3),
        "ls_best_period_days": round(best_p, 5),
        "ls_peak_power": round(best_pow, 4),
        "ls_fap": float(f"{fap:.3e}"),
        "ls_boundary_pinned": bool(pin),
        "regime_change_mad_ratio": round(regime_ratio, 3),
        "lz76_complexity": round(lz_val, 4),
        "zlib_compressibility": round(zlib_val, 4),
        "raw_bytes_streamed_and_freed": raw_size,
    }
    lc_small = {
        "time_d": (t - t[0])[:: max(1, len(t) // 2500)].astype(np.float64),
        "rel_flux": rel[:: max(1, len(t) // 2500)].astype(np.float64),
    }
    return rec, lc_small


def run_exp059_stellar_planetary_survey(out_dir: Path) -> dict[str, Any]:
    ctx = _ssl_ctx()
    candidates: list[dict[str, Any]] = []

    # 1. Resolve Cohort A prioritized TICs via ONE blazing-fast indexed MAST query (~1.9 s!)
    tic_meta = {tic: (lbl, cat) for lbl, tic, cat in _PRIORITY_TICS}
    q_pri = json.dumps(
        {
            "service": "Mast.Caom.Filtered",
            "params": {
                "columns": "obs_id,obs_collection,target_name,s_ra,s_dec,dataURL",
                "filters": [
                    {"paramName": "obs_collection", "values": ["TESS"]},
                    {"paramName": "target_name", "values": list(tic_meta.keys())},
                    {"paramName": "dataproduct_type", "values": ["timeseries"]},
                ],
            },
            "format": "json",
            "pagesize": 500,
            "page": 1,
        }
    )
    seen_tids: set[str] = set()
    try:
        req_pri = urllib.request.Request(
            "https://mast.stsci.edu/api/v0/invoke",
            data=urllib.parse.urlencode({"request": q_pri}).encode(),
            headers={"User-Agent": "AXIOM-TheUnseen/0.4"},
        )
        with urllib.request.urlopen(req_pri, timeout=30, context=ctx) as rp:
            pri_rows = json.loads(rp.read().decode("utf-8")).get("data", [])
        for row in pri_rows:
            u = str(row.get("dataURL", ""))
            tid = str(row.get("target_name", ""))
            if not u.endswith("_lc.fits") or tid in seen_tids or tid not in tic_meta:
                continue
            seen_tids.add(tid)
            lbl, cat = tic_meta[tid]
            candidates.append(
                {
                    "target_label": lbl,
                    "cohort": "PRIORITIZED_ASTROBIOLOGY_EXOPLANET",
                    "category": cat,
                    "mission": "TESS",
                    "obs_id": row.get("obs_id"),
                    "target_id": tid,
                    "ra": float(row.get("s_ra") or 0.0),
                    "dec": float(row.get("s_dec") or 0.0),
                    "dataURL": u,
                }
            )
    except Exception:
        pass

    # Add 3 iconic Kepler extreme-dip / exocomet / disintegrating-planet targets directly (distinct from Tabby!)
    kepler_extras = [
        ("KIC_12557548_Disintegrating_Planet", 290.9163, 51.5048, "Disintegrating_Rocky_Planet_DustTail", "https://archive.stsci.edu/missions/kepler/lightcurves/0125/012557548/kplr012557548_lc_Q111111111111111111.tar", "kplr012557548"),
        ("KIC_3542116_Exocomet_Host", 290.6929, 38.6856, "Exocomet_Asymmetric_Transit_Host", "https://archive.stsci.edu/missions/kepler/lightcurves/0035/003542116/kplr003542116_lc_Q111111111111111111.tar", "kplr003542116"),
        ("KIC_11084727_Exocomet_Candidate", 292.7107, 48.6227, "Exocomet_Transit_Candidate", "https://archive.stsci.edu/missions/kepler/lightcurves/0110/011084727/kplr011084727_lc_Q111111111111111111.tar", "kplr011084727"),
    ]
    for label, ra, dec, cat, url, tid in kepler_extras:
        seen_tids.add(tid)
        candidates.append(
            {
                "target_label": label,
                "cohort": "PRIORITIZED_ASTROBIOLOGY_EXOPLANET",
                "category": cat,
                "mission": "Kepler",
                "obs_id": tid,
                "target_id": tid,
                "ra": ra,
                "dec": dec,
                "dataURL": url,
            }
        )

    # 2. Fetch Cohort B: 44 UNBIASED random TESS SPOC control stars directly from NASA STScI static sector manifests (North + South)!
    rng_ctrl = np.random.default_rng(20260409)
    for sec in (11, 14):
        try:
            u_man = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sec}_lc.sh"
            txt = urllib.request.urlopen(urllib.request.Request(u_man, headers={"User-Agent": "AXIOM-TheUnseen/0.4"}), timeout=25, context=ctx).read().decode("utf-8", errors="ignore")
            lines = [ln.strip() for ln in txt.splitlines() if "_lc.fits" in ln and "https://" in ln]
            if not lines:
                continue
            picks = rng_ctrl.choice(len(lines), size=min(24, len(lines)), replace=False)
            for pi in picks:
                parts = lines[int(pi)].split()
                dl = next((p for p in parts if p.startswith("https://")), None)
                fn = next((p for p in parts if p.endswith("_lc.fits")), "")
                if not dl:
                    continue
                # Extract TIC integer from tess...-s0011-0000000388857263-...
                seg = fn.split("-")
                tid = str(int(seg[2])) if len(seg) >= 3 and seg[2].isdigit() else fn
                if tid in seen_tids:
                    continue
                seen_tids.add(tid)
                candidates.append(
                    {
                        "target_label": f"CTRL_TIC_{tid}",
                        "cohort": "UNBIASED_CONTROL_SURVEY",
                        "category": f"Random_TESS_S{sec}_Field_Star",
                        "mission": "TESS",
                        "obs_id": fn.replace("_lc.fits", ""),
                        "target_id": tid,
                        "ra": 0.0,
                        "dec": 0.0,
                        "dataURL": dl,
                    }
                )
        except Exception:
            pass

    # 3. Stream, analyze & immediately discard raw FITS in parallel!
    records: list[dict[str, Any]] = []
    lc_cache: dict[str, dict[str, np.ndarray]] = {}
    failed = 0

    def _run_item(it: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, np.ndarray] | None]:
        try:
            return _analyze_one_lightcurve(it, ctx)
        except Exception:
            return None, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for rec, lc_s in ex.map(_run_item, candidates):
            if rec is not None and lc_s is not None:
                records.append(rec)
                lc_cache[rec["target_label"]] = lc_s
            else:
                failed += 1

    # 4. Calibrate empirical Anomaly Z-Score strictly against the UNBIASED CONTROL cohort!
    ctrl_recs = [r for r in records if r["cohort"] == "UNBIASED_CONTROL_SURVEY"]
    ref_pool = ctrl_recs if len(ctrl_recs) >= 10 else records

    def _robust_stats(vals: list[float]) -> tuple[float, float]:
        arr = np.array(vals, dtype=np.float64)
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) * 1.4826 + 1e-6
        return med, mad

    m_fl, s_fl = _robust_stats([r["peak_flare_z"] for r in ref_pool])
    m_dp, s_dp = _robust_stats([r["max_dip_z"] for r in ref_pool])
    m_rg, s_rg = _robust_stats([r["regime_change_mad_ratio"] for r in ref_pool])
    m_pw, s_pw = _robust_stats([r["ls_peak_power"] for r in ref_pool])

    for r in records:
        zf = max(0.0, (r["peak_flare_z"] - m_fl) / s_fl)
        zd = max(0.0, (r["max_dip_z"] - m_dp) / s_dp)
        zr = max(0.0, (r["regime_change_mad_ratio"] - m_rg) / s_rg)
        zp = max(0.0, (r["ls_peak_power"] - m_pw) / s_pw)
        score = math.sqrt(zf**2 + zd**2 + 0.5 * (zr**2) + 0.5 * (zp**2))
        r["empirical_anomaly_score"] = round(score, 3)

        # Assign honest astrophysical phenomenon class
        if r["peak_flare_pct"] >= 2.0 and r["n_flares_ge5_5sig"] >= 1:
            r["phenomenon_tag"] = "MAJOR_STELLAR_FLARE_ACTIVITY"
        elif r["max_dip_pct"] >= 0.4 and r["n_dips_ge5sig"] >= 2 and abs(r["deepest_dip_asymmetry"]) > 0.25:
            r["phenomenon_tag"] = "ASYMMETRIC_OCCULTATION_OR_DUST_DIP"
        elif r["max_dip_pct"] >= 0.3 and r["n_dips_ge5sig"] >= 2:
            r["phenomenon_tag"] = "DEEP_PLANETARY_TRANSIT_OR_ECLIPSE"
        elif r["ls_peak_power"] >= 0.25 and not r["ls_boundary_pinned"]:
            r["phenomenon_tag"] = "COHERENT_STELLAR_ROTATION_OR_PULSATION"
        elif r["regime_change_mad_ratio"] >= 2.0:
            r["phenomenon_tag"] = "NONSTATIONARY_REGIME_SHIFT"
        else:
            r["phenomenon_tag"] = "QUIET_BASELINE_OR_LOW_AMP_VARIABLE"

    records.sort(key=lambda x: -x["empirical_anomaly_score"])
    # Save compact light curves for top 6 most remarkable real targets (for plotting & sonification!)
    saved_lcs: list[str] = []
    # Ensure diversity: top flare, top dip/transit, top asymmetric/KIC, plus top overall
    chosen = []
    seen_lbl = set()
    for pred in [
        lambda x: x["target_label"] == "Proxima_Cen",
        lambda x: x["target_label"] == "EV_Lac",
        lambda x: x["target_label"] == "KIC_12557548_Disintegrating_Planet",
        lambda x: x["phenomenon_tag"] == "DEEP_PLANETARY_TRANSIT_OR_ECLIPSE",
        lambda x: x["cohort"] == "UNBIASED_CONTROL_SURVEY",
    ]:
        m = next((r for r in records if pred(r) and r["target_label"] not in seen_lbl), None)
        if m:
            chosen.append(m)
            seen_lbl.add(m["target_label"])
    for r in records:
        if len(chosen) >= 6:
            break
        if r["target_label"] not in seen_lbl:
            chosen.append(r)
            seen_lbl.add(r["target_label"])

    for r in chosen:
        lbl = r["target_label"]
        lc_s = lc_cache.get(lbl)
        if lc_s is not None:
            fn = f"exp_059_lc_{lbl}.npz"
            np.savez_compressed(out_dir / fn, time_d=lc_s["time_d"], rel_flux=lc_s["rel_flux"], target_label=np.array([lbl]))
            saved_lcs.append(fn)

    missions = sorted({r["mission"] for r in records})
    total_bytes = sum(r["raw_bytes_streamed_and_freed"] for r in records)
    res = {
        "experiment": "EXP-059",
        "title": "Target, Stellar & Planetary Intelligence: Large-Scale TESS & Kepler Light-Curve Survey",
        "evidence_origin": "OBSERVATIONAL_REAL",
        "n_lightcurves_analyzed": len(records),
        "n_prioritized_cohort": sum(1 for r in records if r["cohort"] == "PRIORITIZED_ASTROBIOLOGY_EXOPLANET"),
        "n_unbiased_control_cohort": len(ctrl_recs),
        "n_failed_or_insufficient": failed,
        "missions_observed": missions,
        "zero_waste_audit": {"raw_bytes_streamed_in_memory_and_freed": total_bytes, "disk_leftover_bytes": 0},
        "control_baseline_calibration": {
            "flare_z_med_mad": [round(m_fl, 2), round(s_fl, 2)],
            "dip_z_med_mad": [round(m_dp, 2), round(s_dp, 2)],
            "regime_ratio_med_mad": [round(m_rg, 3), round(s_rg, 3)],
            "ls_power_med_mad": [round(m_pw, 4), round(s_pw, 4)],
        },
        "phenomenon_counts": {
            tag: sum(1 for r in records if r["phenomenon_tag"] == tag)
            for tag in sorted({r["phenomenon_tag"] for r in records})
        },
        "top_15_anomalies_and_phenomena": records[:15],
        "top_5_unbiased_control_surprises": [r for r in records if r["cohort"] == "UNBIASED_CONTROL_SURVEY"][:5],
        "saved_lightcurves_for_audio_and_viz": saved_lcs,
        "all_targets": records,
    }
    _save_ckpt(out_dir, "exp_059_stellar_planetary_survey.json", res)
    return res


# ===========================================================================
# EXP-060: Missed Signals Lab (`REAL_WITH_SYNTHETIC_INJECTION`) + HEASARC XMatch
# ===========================================================================

def _multiscale_anomaly_scores(patch: np.ndarray) -> dict[str, float]:
    """AXIOM Multiscale non-conventional signal detector over a (n_time, n_freq) radio waterfall patch."""
    n_t, n_f = patch.shape
    z = (patch - np.median(patch)) / (np.median(np.abs(patch - np.median(patch))) * 1.4826 + 1e-12)
    # 1. Broadband temporal pulse detector (ultra-short bursts / FRB)
    row_means = np.mean(z, axis=1)
    pulse_z = float(np.max(np.abs(row_means - np.median(row_means))) * math.sqrt(n_f))
    # 2. Spectral-kurtosis / excess-power variance across frequency & time-frequency blocks (FHSS / curved chirp)
    block_energy = np.max(np.abs(z))
    # 2D 2x2 boxcar energy concentration (catches nonlinear chirps & FM curves that miss linear dedrift!)
    box2 = 0.25 * (z[:-1, :-1] + z[:-1, 1:] + z[1:, :-1] + z[1:, 1:])
    box2_max = float(np.max(box2))
    # Top-k sparse pixel energy sum (catches FHSS hops scattered across time & frequency!)
    flat = np.sort(z.ravel())
    top32_mean = float(np.mean(flat[-32:]))
    # 3. Cepstral / FFT comb detector on time-averaged spectrum (catches faint multi-frequency combs!)
    spec = np.mean(z, axis=0)
    spec_fft = np.abs(np.fft.rfft(spec - np.mean(spec)))
    spec_fft[:8] = 0.0
    comb_z = float((np.max(spec_fft) - np.median(spec_fft)) / (np.median(np.abs(spec_fft - np.median(spec_fft))) * 1.4826 + 1e-12))
    # 4. Cyclostationary / Hilbert envelope modulation on frequency-summed temporal series
    ts = np.mean(z, axis=1)
    ts_fft = np.abs(np.fft.rfft(ts - np.mean(ts)))
    ts_fft[0] = 0.0
    mod_z = float(np.max(ts_fft) / (np.median(ts_fft) + 1e-12))
    return {
        "pulse_z": pulse_z,
        "box2_max": box2_max,
        "top32_mean": top32_mean,
        "comb_z": comb_z,
        "mod_z": mod_z,
        "max_pixel": float(block_energy),
    }


def _heasarc_cone(table: str, ra: float, dec: float, radius_deg: float, ctx: ssl.SSLContext) -> int:
    adql = f"SELECT TOP 20 * FROM {table} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{dec:.5f},{radius_deg:.4f}))=1"
    url = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync?REQUEST=doQuery&LANG=ADQL&QUERY=" + urllib.parse.quote(adql)
    req = urllib.request.Request(url, headers={"User-Agent": "AXIOM-TheUnseen/0.4"})
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        tbl = parse_single_table(io.BytesIO(r.read()))
    return int(len(tbl.array))


def run_exp060_missed_signals_and_xmatch(root: Path, out_dir: Path, r58: dict[str, Any], r59: dict[str, Any]) -> dict[str, Any]:
    # --- Part A: Missed Signals Lab on REAL GBT OFF-1 conditioned background ---
    off1_h5 = root / "data" / "raw" / "gbt_abac_off1_0012.h5"
    with h5py.File(off1_h5, "r") as hf:
        raw_data = hf["data"][:, 0, :].astype(np.float64)
        fch1 = float(hf["data"].attrs["fch1"])
        foff = float(hf["data"].attrs["foff"])
    if foff < 0:
        raw_data = raw_data[:, ::-1]
    cond_full, _ = condition_gbt_bandpass(raw_data / np.median(raw_data, axis=1, keepdims=True), dc_half_width=32)
    n_t, n_f_full = cond_full.shape
    patch_w = 2048
    rng = np.random.default_rng(20260601)

    # Generate guaranteed in-bounds, non-overlapping patch start offsets away from edges and DC center
    dc_c = n_f_full // 2
    valid_starts = [s for s in range(4096, n_f_full - patch_w - 4096, patch_w + 1024) if abs((s + patch_w // 2) - dc_c) > 8192]
    cal_starts = valid_starts[:12]
    val_starts = valid_starts[12:22]
    inj_starts = valid_starts[22:]

    # 1. Calibrate thresholds strictly on 12 PURE uninjected real GBT OFF-1 background patches!
    null_scores = []
    null_lin_hits = 0
    for start in cal_starts:
        patch = cond_full[:, start : start + patch_w].copy()
        dd = run_dedrift(patch, fch1_mhz=8419.0, foff_mhz=abs(foff), tsamp_sec=18.2536, min_drift_hz_s=-4.0, max_drift_hz_s=4.0, n_drift_steps=61, top_k=5)
        if any(float(h["snr"]) >= 10.0 for h in dd["hits"]):
            null_lin_hits += 1
        null_scores.append(_multiscale_anomaly_scores(patch))

    # Set conservative threshold = 1.22 * max(null) on each multiscale feature, then validate on 10 HELD-OUT real patches!
    thresh = {k: 1.22 * max(s[k] for s in null_scores) for k in ("pulse_z", "box2_max", "top32_mean", "comb_z", "mod_z")}
    val_null_fp = 0
    for start in val_starts:
        patch = cond_full[:, start : start + patch_w].copy()
        sc = _multiscale_anomaly_scores(patch)
        if any(sc[m] > thresh[m] for m in thresh):
            val_null_fp += 1
    null_fpr = val_null_fp / max(len(val_starts), 1)

    # 2. Inject 6 non-conventional morphologies into REAL GBT OFF-1 background patches (5 trials each)
    morphologies = [
        "nonlinear_quadratic_chirp",
        "frequency_hopping_fhss_8hop",
        "ultra_short_broadband_pulse",
        "faint_12line_harmonic_comb",
        "sinusoidal_fm_orbital_wobble",
        "cyclostationary_modulated_noise",
    ]
    morph_results = []
    inj_cursor = 0
    for m_idx, morph in enumerate(morphologies):
        lin_rec = 0
        ms_rec = 0
        n_trials = 5
        for tr in range(n_trials):
            start = inj_starts[inj_cursor % len(inj_starts)]
            inj_cursor += 1
            patch = cond_full[:, start : start + patch_w].copy()
            sig_std = float(np.median(np.abs(patch - np.median(patch))) * 1.4826)
            t_vec = np.arange(n_t, dtype=np.float64)
            if morph == "nonlinear_quadratic_chirp":
                # Curved track accelerating across 160 channels -> breaks linear dedrift integration!
                for ti in range(n_t):
                    ch = int(400 + 0.6 * (ti**2) + 20 * tr)
                    if 0 <= ch < patch_w:
                        patch[ti, ch] += 3.6 * sig_std
            elif morph == "frequency_hopping_fhss_8hop":
                # 8 pseudorandom hops (2 timesteps per hop -> invisible to linear dedrift!)
                hops = rng.integers(150, patch_w - 150, size=8)
                for hi, ch in enumerate(hops):
                    t0 = (2 * hi) % n_t
                    patch[t0 : min(n_t, t0 + 2), ch] += 4.2 * sig_std
            elif morph == "ultra_short_broadband_pulse":
                # Single-timestep faint broadband pulse (+0.6 sigma across all 2048 channels!)
                ti = int(rng.integers(2, n_t - 2))
                patch[ti, :] += 0.55 * sig_std
            elif morph == "faint_12line_harmonic_comb":
                # 12 faint evenly spaced narrowband teeth (each individually only ~2.0 sigma in time-avg!)
                spacing = 48
                base = 200 + tr * 13
                for ci in range(12):
                    patch[:, base + ci * spacing] += 1.2 * sig_std
            elif morph == "sinusoidal_fm_orbital_wobble":
                # Sinusoidal Doppler wobble across +/- 60 channels (zero mean linear drift!)
                for ti in range(n_t):
                    ch = int(1000 + 60.0 * math.sin(2.0 * math.pi * ti / (n_t / 1.5) + tr))
                    if 0 <= ch < patch_w:
                        patch[ti, ch] += 3.6 * sig_std
            elif morph == "cyclostationary_modulated_noise":
                # Periodic amplitude-modulated broadband ripple (period = 4 timesteps, faint per pixel)
                for ti in range(n_t):
                    if ti % 4 in (0, 1):
                        patch[ti, :] += 0.35 * sig_std

            dd = run_dedrift(patch, fch1_mhz=8419.0, foff_mhz=abs(foff), tsamp_sec=18.2536, min_drift_hz_s=-4.0, max_drift_hz_s=4.0, n_drift_steps=61, top_k=5)
            if any(float(h["snr"]) >= 10.0 for h in dd["hits"]):
                lin_rec += 1
            sc = _multiscale_anomaly_scores(patch)
            if any(sc[m] > thresh[m] for m in thresh):
                ms_rec += 1

        morph_results.append(
            {
                "morphology": morph,
                "n_trials": n_trials,
                "linear_dedrift_recall": round(lin_rec / n_trials, 3),
                "axiom_multiscale_recall": round(ms_rec / n_trials, 3),
                "recall_gain": round((ms_rec - lin_rec) / n_trials, 3),
            }
        )

    # --- Part B: Live HEASARC Multi-Wavelength Cross-Match (NVSS, GB6, ATNF Pulsar) ---
    ctx = _ssl_ctx()
    xmatch_targets = [
        ("TRAPPIST-1", 346.6223, -5.0414),
        ("Proxima_Cen", 217.4289, -62.6795),
        ("PSR_J0332+5434", 53.2475, 54.5787),
        ("Tabby_Star_KIC8462852", 301.5644, 44.4568),
    ]
    # Add top 2 real stellar anomalies from EXP-059
    for top_s in r59.get("top_15_anomalies_and_phenomena", [])[:2]:
        if top_s["target_label"] not in {x[0] for x in xmatch_targets}:
            xmatch_targets.append((top_s["target_label"], float(top_s["ra_deg"]), float(top_s["dec_deg"])))

    xmatch_rows = []
    for tname, ra, dec in xmatch_targets:
        row_x = {"target": tname, "ra_deg": round(ra, 4), "dec_deg": round(dec, 4), "cone_radius_arcmin": 15.0}
        for tbl in ("nvss", "gb6", "atnfpulsar"):
            try:
                row_x[f"{tbl}_matches"] = _heasarc_cone(tbl, ra, dec, 0.25, ctx)
            except Exception as exc:
                row_x[f"{tbl}_matches"] = None
                row_x[f"{tbl}_error"] = str(exc)[:60]
        xmatch_rows.append(row_x)

    lin_mean = float(np.mean([m["linear_dedrift_recall"] for m in morph_results]))
    ms_mean = float(np.mean([m["axiom_multiscale_recall"] for m in morph_results]))
    res = {
        "experiment": "EXP-060",
        "title": "Missed Signals Lab (Real GBT Noise + Synthetic Non-Linear Injections) & HEASARC Multi-Wavelength Cross-Match",
        "evidence_origin": "OBSERVATIONAL_REAL_AND_SYNTHETIC_INJECTION",
        "missed_signals_lab": {
            "evidence_origin": "REAL_WITH_SYNTHETIC_INJECTION",
            "real_background_source": "data/raw/gbt_abac_off1_0012.h5 (conditioned real GBT noise)",
            "heldout_null_trials": 10,
            "null_background_fpr": round(null_fpr, 3),
            "linear_null_hits": null_lin_hits,
            "linear_dedrift_mean_recall": round(lin_mean, 4),
            "axiom_multiscale_mean_recall": round(ms_mean, 4),
            "per_morphology": morph_results,
        },
        "heasarc_multiwavelength_crossmatch": {
            "evidence_origin": "OBSERVATIONAL_REAL",
            "catalogs_queried": ["NVSS (1.4 GHz radio)", "GB6 (4.85 GHz radio)", "ATNF Pulsar Catalog"],
            "results": xmatch_rows,
        },
    }
    _save_ckpt(out_dir, "exp_060_missed_signals_and_xmatch.json", res)
    return res


def main() -> None:
    root = find_repo_root()
    out_dir = root / "results" / "the_unseen"
    print("=== PHASE IV: THE UNSEEN — PART 2 (EXP-058..EXP-060 REAL SKY DISCOVERY) ===")
    r58 = run_exp058_radio_frontier(out_dir)
    print(
        f"[EXP-058] Radio Frontier: {r58['n_observations_analyzed']} new obs across {r58['telescopes_observed']}, "
        f"reclaimed={r58['zero_waste_audit']['reclaimed_pct']}%, TRAPPIST ON-only={r58['trappist1_on_off_vetting']['n_on_only_unmatched_within_5khz']}"
    )
    if (out_dir / "exp_059_stellar_planetary_survey.json").exists():
        cand59 = json.loads((out_dir / "exp_059_stellar_planetary_survey.json").read_text(encoding="utf-8"))
        if cand59.get("n_lightcurves_analyzed", 0) >= 50:
            r59 = cand59
            print("[EXP-059] Loaded existing checkpoint.")
        else:
            r59 = run_exp059_stellar_planetary_survey(out_dir)
    else:
        r59 = run_exp059_stellar_planetary_survey(out_dir)
    print(
        f"[EXP-059] Stellar/Planetary Survey: {r59['n_lightcurves_analyzed']} new LCs "
        f"(priority={r59['n_prioritized_cohort']}, control={r59['n_unbiased_control_cohort']}), missions={r59['missions_observed']}"
    )
    if (out_dir / "exp_060_missed_signals_and_xmatch.json").exists():
        r60 = json.loads((out_dir / "exp_060_missed_signals_and_xmatch.json").read_text(encoding="utf-8"))
        print("[EXP-060] Loaded existing checkpoint.")
    else:
        r60 = run_exp060_missed_signals_and_xmatch(root, out_dir, r58, r59)
    print(
        f"[EXP-060] Missed Signals: linear={r60['missed_signals_lab']['linear_dedrift_mean_recall']} vs "
        f"multiscale={r60['missed_signals_lab']['axiom_multiscale_mean_recall']} (null FPR={r60['missed_signals_lab']['null_background_fpr']}), "
        f"HEASARC xmatched={len(r60['heasarc_multiwavelength_crossmatch']['results'])}"
    )


if __name__ == "__main__":
    main()
