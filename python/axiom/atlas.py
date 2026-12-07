"""AXIOM Atlas v2: Streaming open-science ingestion, SHA-256 provenance, GBT ABAC cadence, GW170814, and NOAA SWPC."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any
import urllib.request

import h5py
import hdf5plugin  # noqa: F401 - registers Bitshuffle/LZ4 filters for Breakthrough Listen HDF5
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from axiom.bridge import find_repo_root

USER_AGENT = "AXIOM-Scientific-Atlas/0.2"

# Breakthrough Listen Green Bank Telescope (GBT) Real ABAC ON-OFF Cadence (Voyager 1, 2020-07-16)
BL_BASE = "http://blpd14.ssl.berkeley.edu/voyager_2020/single_coarse_channel/"
GBT_ABAC_URLS = {
    "voyager1_gbt_2020": (
        BL_BASE + "single_coarse_guppi_59046_80036_DIAG_VOYAGER-1_0011.rawspec.0000.h5",
        "voyager1_gbt_2020.h5",
    ),
    "gbt_abac_off1_0012": (
        BL_BASE + "single_coarse_guppi_59046_80354_DIAG_VOYAGER-1_0012.rawspec.0000.h5",
        "gbt_abac_off1_0012.h5",
    ),
    "gbt_abac_on2_0013": (
        BL_BASE + "single_coarse_guppi_59046_80672_DIAG_VOYAGER-1_0013.rawspec.0000.h5",
        "gbt_abac_on2_0013.h5",
    ),
    "gbt_abac_off2_0014": (
        BL_BASE + "single_coarse_guppi_59046_80989_DIAG_VOYAGER-1_0014.rawspec.0000.h5",
        "gbt_abac_off2_0014.h5",
    ),
    "gbt_abacad_on3_0015": (
        BL_BASE + "single_coarse_guppi_59046_81310_DIAG_VOYAGER-1_0015.rawspec.0000.h5",
        "gbt_abacad_on3_0015.h5",
    ),
    "gbt_abacad_off3_0016": (
        BL_BASE + "single_coarse_guppi_59046_81628_DIAG_VOYAGER-1_0016.rawspec.0000.h5",
        "gbt_abacad_off3_0016.h5",
    ),
    "gbt_hires_on1_0011": (
        BL_BASE + "single_coarse_guppi_59046_80036_DIAG_VOYAGER-1_0011.rawspec.0002.h5",
        "gbt_hires_on1_0011.h5",
    ),
    "gbt_hires_off1_0012": (
        BL_BASE + "single_coarse_guppi_59046_80354_DIAG_VOYAGER-1_0012.rawspec.0002.h5",
        "gbt_hires_off1_0012.h5",
    ),
}

VOYAGER1_GBT_URL = GBT_ABAC_URLS["voyager1_gbt_2020"][0]

NASA_PSCOMPPARS_URL = (
    "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?"
    "query=select+top+500+pl_name,hostname,pl_rade,pl_bmasse,pl_dens,pl_eqt,"
    "pl_insol,pl_orbper,st_teff,st_rad,st_mass,sy_dist,tran_flag+"
    "from+pscomppars+where+pl_eqt+is+not+null+and+pl_rade+is+not+null&format=json"
)
NASA_K218B_URL = (
    "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?"
    "query=select+pl_name,hostname,pl_rade,pl_bmasse,pl_dens,pl_eqt,"
    "pl_insol,pl_orbper,st_teff,st_rad,st_mass,sy_dist,tran_flag+"
    "from+pscomppars+where+pl_name=%27K2-18+b%27&format=json"
)
NASA_TRANSITSPEC_URL = (
    "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?"
    "query=select+top+400+*+from+transitspec+where+plntransdep+is+not+null&format=json"
)

LIGO_GW150914_H1_URL = (
    "https://gwosc.org/eventapi/json/GWTC-1-confident/GW150914/v3/"
    "H-H1_GWOSC_4KHZ_R1-1126259447-32.hdf5"
)
LIGO_GW150914_L1_URL = (
    "https://gwosc.org/eventapi/json/GWTC-1-confident/GW150914/v3/"
    "L-L1_GWOSC_4KHZ_R1-1126259447-32.hdf5"
)

GW170814_URLS = {
    "ligo_gw170814_h1": (
        "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170814/v3/"
        "H-H1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
        "H-H1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
    ),
    "ligo_gw170814_l1": (
        "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170814/v3/"
        "L-L1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
        "L-L1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
    ),
    "virgo_gw170814_v1": (
        "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170814/v3/"
        "V-V1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
        "V-V1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
    ),
}

NOAA_URLS = {
    "noaa_f107_solar_flux": (
        "https://services.swpc.noaa.gov/json/f107_cm_flux.json",
        "noaa_f107_cm_flux.json",
    ),
    "noaa_planetary_kp": (
        "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json",
        "noaa_planetary_k_index.json",
    ),
    "noaa_goes_xrays_7d": (
        "https://services.swpc.noaa.gov/json/goes/primary/xrays-7-day.json",
        "noaa_goes_xrays_7d.json",
    ),
    "noaa_rtsw_mag_1m": (
        "https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json",
        "noaa_rtsw_mag_1m.json",
    ),
    "noaa_rtsw_wind_1m": (
        "https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json",
        "noaa_rtsw_wind_1m.json",
    ),
}

PHASE3_EXTRA_URLS = {
    "ligo_gw170817_h1": (
        "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/H-H1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
        "H-H1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
    ),
    "ligo_gw170817_l1": (
        "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/L-L1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
        "L-L1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
    ),
    "virgo_gw170817_v1": (
        "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/V-V1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
        "V-V1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
    ),
    "ligo_gw190521_h1": (
        "https://gwosc.org/eventapi/json/GWTC-2.1-confident/GW190521/v4/H-H1_GWOSC_4KHZ_R1-1242442952-32.hdf5",
        "H-H1_GWOSC_4KHZ_R1-1242442952-32.hdf5",
    ),
    "ligo_gw190521_l1": (
        "https://gwosc.org/eventapi/json/GWTC-2.1-confident/GW190521/v4/L-L1_GWOSC_4KHZ_R1-1242442952-32.hdf5",
        "L-L1_GWOSC_4KHZ_R1-1242442952-32.hdf5",
    ),
    "virgo_gw190521_v1": (
        "https://gwosc.org/eventapi/json/GWTC-2.1-confident/GW190521/v4/V-V1_GWOSC_4KHZ_R1-1242442952-32.hdf5",
        "V-V1_GWOSC_4KHZ_R1-1242442952-32.hdf5",
    ),
    "mast_kepler_tabby_q16": (
        "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:Kepler/url/missions/kepler/lightcurves/0084/008462852/kplr008462852-2013098041711_llc.fits",
        "kepler_tabby_kic8462852_q16.fits",
    ),
    "nasa_tess_exoplanets": (
        "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+top+300+pl_name,hostname,disc_facility,pl_orbper,pl_rade,pl_bmasse,pl_eqt,st_teff,sy_dist+from+pscomppars+where+disc_facility+like+%27%25TESS%25%27+and+pl_rade+is+not+null&format=json",
        "nasa_tess_exoplanets.json",
    ),
    "zenodo_dwingeloo_b0329": (
        "https://zenodo.org/api/records/17068634/files/pulsar-timing-excel.xlsx/content",
        "dwingeloo_pulsar_b0329_timing.xlsx",
    ),
}

LOFAR_ROAD_ZENODO_URL = "https://zenodo.org/api/records/8028045"

REMOTE_CATALOG_PROBES = {
    "simbad_tap": "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?request=doQuery&lang=adql&format=json&query=SELECT+TOP+1+main_id+FROM+basic",
    "gaia_dr3_tap": "https://gea.esac.esa.int/tap-server/tap/sync?request=doQuery&lang=adql&format=json&query=SELECT+TOP+1+source_id+FROM+gaiadr3.gaia_source",
    "vizier_chime_frb": "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync?request=doQuery&lang=adql&format=json&query=SELECT+TOP+1+*+FROM+%22J/ApJS/257/59/table2%22",
}


def data_dir() -> Path:
    return find_repo_root() / "data"


def manifest_path() -> Path:
    return data_dir() / "manifest.json"


def _load_manifest() -> dict[str, Any]:
    mp = manifest_path()
    if mp.exists():
        data = json.loads(mp.read_text(encoding="utf-8"))
        data.setdefault("datasets", {})
        data.setdefault("unreachable_sources", {})
        return data
    return {"datasets": {}, "unreachable_sources": {}}


def _save_manifest(manifest: dict[str, Any]) -> None:
    mp = manifest_path()
    mp.parent.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def _current_raw_cache_mb(raw_dir: Path) -> float:
    if not raw_dir.exists():
        return 0.0
    total = sum(p.stat().st_size for p in raw_dir.iterdir() if p.is_file())
    return total / (1024.0 * 1024.0)


def stream_download(
    url: str,
    dest: Path,
    dataset_key: str,
    max_single_file_mb: float = 120.0,
    max_total_cache_mb: float = 10240.0,
) -> dict[str, Any]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        sha = compute_sha256(dest)
        entry = {
            "key": dataset_key,
            "url": url,
            "local_path": str(dest.relative_to(find_repo_root())).replace("\\", "/"),
            "size_bytes": dest.stat().st_size,
            "sha256": sha,
            "downloaded_utc": datetime.now(timezone.utc).isoformat(),
            "cached": True,
        }
        m = _load_manifest()
        m["datasets"][dataset_key] = entry
        _save_manifest(m)
        return entry

    if _current_raw_cache_mb(dest.parent) > max_total_cache_mb:
        raise RuntimeError(f"Raw cache exceeds budget of {max_total_cache_mb} MB")

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp_dest = dest.with_suffix(dest.suffix + ".part")
    h = hashlib.sha256()
    total_bytes = 0
    max_bytes = int(max_single_file_mb * 1024 * 1024)

    with urllib.request.urlopen(req, timeout=90) as resp, tmp_dest.open("wb") as out:
        while chunk := resp.read(1024 * 1024):
            total_bytes += len(chunk)
            if total_bytes > max_bytes:
                tmp_dest.unlink(missing_ok=True)
                raise RuntimeError(f"Download {url} exceeded {max_single_file_mb} MB budget")
            out.write(chunk)
            h.update(chunk)

    tmp_dest.replace(dest)
    entry = {
        "key": dataset_key,
        "url": url,
        "local_path": str(dest.relative_to(find_repo_root())).replace("\\", "/"),
        "size_bytes": total_bytes,
        "sha256": h.hexdigest(),
        "downloaded_utc": datetime.now(timezone.utc).isoformat(),
        "cached": False,
    }
    m = _load_manifest()
    m["datasets"][dataset_key] = entry
    _save_manifest(m)
    return entry


def fetch_voyager1_gbt() -> Path:
    dest = data_dir() / "raw" / "voyager1_gbt_2020.h5"
    stream_download(VOYAGER1_GBT_URL, dest, "voyager1_gbt_2020", max_single_file_mb=80.0)
    return dest


def fetch_gbt_abac_cadence() -> dict[str, Path]:
    paths: dict[str, Path] = {}
    for key, (url, fname) in GBT_ABAC_URLS.items():
        dest = data_dir() / "raw" / fname
        stream_download(url, dest, key, max_single_file_mb=80.0)
        paths[key] = dest
    return paths


def inspect_gbt_header(h5_path: Path) -> dict[str, Any]:
    with h5py.File(h5_path, "r") as f:
        dset = f["data"]
        attrs = dict(dset.attrs)
        src = attrs.get("source_name", b"UNKNOWN")
        if isinstance(src, bytes):
            src = src.decode("utf-8", errors="replace")
        return {
            "path": str(h5_path),
            "source_name": str(src),
            "shape": [int(x) for x in dset.shape],
            "fch1_mhz": float(attrs["fch1"]),
            "foff_mhz": float(attrs["foff"]),
            "tsamp_sec": float(attrs["tsamp"]),
            "tstart_mjd": float(attrs["tstart"]),
            "src_raj_hr": float(attrs.get("src_raj", np.nan)),
            "src_dej_deg": float(attrs.get("src_dej", np.nan)),
            "telescope_id": int(attrs.get("telescope_id", -1)),
        }


def load_gbt_waterfall_slice(
    h5_path: Path | None = None,
    freq_min_mhz: float | None = None,
    freq_max_mhz: float | None = None,
    chan_start: int | None = None,
    chan_end: int | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    path = h5_path or (data_dir() / "raw" / "voyager1_gbt_2020.h5")
    with h5py.File(path, "r") as f:
        dset = f["data"]
        attrs = dict(dset.attrs)
        fch1 = float(attrs["fch1"])
        foff = float(attrs["foff"])
        tsamp = float(attrs["tsamp"])
        tstart = float(attrs["tstart"])
        source_name = attrs.get("source_name", b"VOYAGER-1")
        if isinstance(source_name, bytes):
            source_name = source_name.decode("utf-8", errors="replace")

        n_time, n_pol, n_freq = dset.shape
        if chan_start is not None and chan_end is not None:
            lo = max(0, int(chan_start))
            hi = min(n_freq, int(chan_end))
        elif freq_min_mhz is not None and freq_max_mhz is not None:
            ch_a = int(round((freq_min_mhz - fch1) / foff))
            ch_b = int(round((freq_max_mhz - fch1) / foff))
            lo = max(0, min(ch_a, ch_b))
            hi = min(n_freq, max(ch_a, ch_b) + 1)
        else:
            lo, hi = 0, n_freq

        data_slice = np.asarray(dset[:, 0, lo:hi], dtype=np.float32)
        slice_fch1 = fch1 + lo * foff

    meta = {
        "source_name": str(source_name),
        "fch1_mhz": float(slice_fch1),
        "foff_mhz": float(foff),
        "tsamp_sec": float(tsamp),
        "tstart_mjd": float(tstart),
        "src_raj_hr": float(attrs.get("src_raj", np.nan)),
        "src_dej_deg": float(attrs.get("src_dej", np.nan)),
        "n_time": int(data_slice.shape[0]),
        "n_freq": int(data_slice.shape[1]),
        "global_n_freq": int(n_freq),
        "chan_offset": int(lo),
    }
    return data_slice, meta


def fetch_nasa_exoplanets() -> tuple[Path, Path]:
    raw_dir = data_dir() / "raw"
    proc_dir = data_dir() / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)

    ps_json = raw_dir / "nasa_pscomppars.json"
    k2_json = raw_dir / "nasa_k218b.json"
    tr_json = raw_dir / "nasa_transitspec.json"

    stream_download(NASA_PSCOMPPARS_URL, ps_json, "nasa_exoplanets_pscomppars")
    stream_download(NASA_K218B_URL, k2_json, "nasa_exoplanets_k218b")
    stream_download(NASA_TRANSITSPEC_URL, tr_json, "nasa_exoplanets_transitspec")

    ps_rows = json.loads(ps_json.read_text(encoding="utf-8"))
    k2_rows = json.loads(k2_json.read_text(encoding="utf-8"))
    seen = {r.get("pl_name") for r in ps_rows}
    for r in k2_rows:
        if r.get("pl_name") not in seen:
            ps_rows.append(r)

    ps_parquet = proc_dir / "nasa_exoplanets.parquet"
    pq.write_table(pa.Table.from_pylist(ps_rows), ps_parquet)

    tr_rows = json.loads(tr_json.read_text(encoding="utf-8"))
    tr_parquet = proc_dir / "nasa_transitspec.parquet"
    pq.write_table(pa.Table.from_pylist(tr_rows), tr_parquet)

    return ps_parquet, tr_parquet


def fetch_ligo_gw150914() -> tuple[Path, Path]:
    h1_path = data_dir() / "raw" / "H-H1_GWOSC_4KHZ_R1-1126259447-32.hdf5"
    l1_path = data_dir() / "raw" / "L-L1_GWOSC_4KHZ_R1-1126259447-32.hdf5"
    stream_download(LIGO_GW150914_H1_URL, h1_path, "ligo_gw150914_h1")
    stream_download(LIGO_GW150914_L1_URL, l1_path, "ligo_gw150914_l1")
    return h1_path, l1_path


def fetch_ligo_virgo_gw170814() -> dict[str, Path]:
    out: dict[str, Path] = {}
    for key, (url, fname) in GW170814_URLS.items():
        dest = data_dir() / "raw" / fname
        stream_download(url, dest, key, max_single_file_mb=20.0)
        out[key] = dest
    return out


def fetch_noaa_solar_spaceweather() -> dict[str, Path]:
    out: dict[str, Path] = {}
    for key, (url, fname) in NOAA_URLS.items():
        dest = data_dir() / "raw" / fname
        stream_download(url, dest, key, max_single_file_mb=25.0)
        out[key] = dest
    return out


def load_ligo_strain(hdf5_path: Path) -> tuple[np.ndarray, float, float]:
    with h5py.File(hdf5_path, "r") as f:
        strain = np.asarray(f["strain"]["Strain"][:], dtype=np.float64)
        dt = float(f["strain"]["Strain"].attrs["Xspacing"])
        t0 = float(f["strain"]["Strain"].attrs["Xstart"])
    return strain, 1.0 / dt, t0


def inspect_lofar_road_zenodo() -> dict[str, Any]:
    meta_path = data_dir() / "raw" / "lofar_road_zenodo.json"
    stream_download(LOFAR_ROAD_ZENODO_URL, meta_path, "lofar_road_zenodo_meta")
    record = json.loads(meta_path.read_text(encoding="utf-8"))
    road_file = next(
        (f for f in record.get("files", []) if f.get("key") == "ROAD_dataset.h5"),
        None,
    )
    magic_ok = False
    if road_file:
        url = road_file["links"]["self"]
        req = urllib.request.Request(
            url, headers={"Range": "bytes=0-511", "User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            header = resp.read(16)
            magic_ok = header.startswith(b"\x89HDF\r\n\x1a\n")

    return {
        "record_id": record.get("id"),
        "title": record.get("metadata", {}).get("title"),
        "file_key": road_file.get("key") if road_file else None,
        "size_bytes": road_file.get("size") if road_file else None,
        "hdf5_magic_verified_via_http_range": magic_ok,
    }


def probe_remote_catalogs() -> dict[str, Any]:
    """Probe external astronomical catalog endpoints and record unreachable status transparently."""
    status: dict[str, Any] = {}
    m = _load_manifest()
    for name, url in REMOTE_CATALOG_PROBES.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=6) as resp:
                status[name] = {
                    "reachable": True,
                    "http_status": resp.status,
                    "checked_utc": datetime.now(timezone.utc).isoformat(),
                }
                m["unreachable_sources"].pop(name, None)
        except Exception as exc:
            entry = {
                "reachable": False,
                "url": url,
                "error": str(exc),
                "checked_utc": datetime.now(timezone.utc).isoformat(),
            }
            status[name] = entry
            m["unreachable_sources"][name] = entry
    _save_manifest(m)
    return status


def fetch_phase3_datasets() -> dict[str, Any]:
    out: dict[str, Any] = {}
    m = _load_manifest()
    for key, (url, fname) in PHASE3_EXTRA_URLS.items():
        dest = data_dir() / "raw" / fname
        try:
            stream_download(url, dest, key, max_single_file_mb=50.0)
            out[key] = str(dest)
        except Exception as exc:
            entry = {
                "reachable": False,
                "url": url,
                "error": str(exc),
                "checked_utc": datetime.now(timezone.utc).isoformat(),
            }
            m["unreachable_sources"][key] = entry
            out[key] = {"unreachable": True, "error": str(exc)}
    _save_manifest(m)
    return out


def fetch_all_datasets(include_phase2: bool = True, include_phase3: bool = True) -> dict[str, Any]:
    res: dict[str, Any] = {}
    if include_phase2:
        gbt = fetch_gbt_abac_cadence()
        res["gbt_abacad_cadence"] = {k: str(v) for k, v in gbt.items()}
        gw17 = fetch_ligo_virgo_gw170814()
        res["ligo_virgo_gw170814"] = {k: str(v) for k, v in gw17.items()}
        noaa = fetch_noaa_solar_spaceweather()
        res["noaa_spaceweather"] = {k: str(v) for k, v in noaa.items()}
        res["remote_catalog_probes"] = probe_remote_catalogs()
    else:
        res["voyager1_h5"] = str(fetch_voyager1_gbt())
    if include_phase3:
        res["phase3_multisource"] = fetch_phase3_datasets()

    ps_pq, tr_pq = fetch_nasa_exoplanets()
    h1, l1 = fetch_ligo_gw150914()
    lofar = inspect_lofar_road_zenodo()
    res["nasa_pscomppars_parquet"] = str(ps_pq)
    res["nasa_transitspec_parquet"] = str(tr_pq)
    res["ligo_h1_h5"] = str(h1)
    res["ligo_l1_h5"] = str(l1)
    res["lofar_road_remote"] = lofar
    return res
