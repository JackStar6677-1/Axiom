# PROJECT AXIOM — Scientific Datasets & Provenance (`DATASETS.md`)

All empirical datasets are ingested via `axiom.atlas` with automatic SHA-256 checksums recorded in `data/manifest.json`. Total local raw cache is strictly kept under `53 MB` via targeted HDF5 channel slicing and HTTP `Range` inspection for multi-gigabyte archives.

## Tracked Public Datasets (`data/manifest.json`)

| Key | Source / Observatory | Format | Size | SHA-256 (prefix) | Local Path |
|---|---|---|---|---|---|
| `voyager1_gbt_2020` | Breakthrough Listen / Green Bank Telescope (`VOYAGER-1`) | Bitshuffle/LZ4 HDF5 `(16, 1, 1048576)` | `49,768,391 B` (`47.46 MiB`) | `a4f9d9da015b4d45...` | `data/raw/voyager1_gbt_2020.h5` |
| `nasa_exoplanets_pscomppars` | NASA Exoplanet Archive TAP (`pscomppars`, 501 worlds incl. `K2-18 b`) | JSON → Apache Parquet | `146,791 B` | `eef7ee7206a03b62...` | `data/raw/nasa_pscomppars.json` |
| `nasa_exoplanets_k218b` | NASA Exoplanet Archive TAP (`K2-18 b` parameters) | JSON → Merged Parquet | `285 B` | `fff7725019f26f8b...` | `data/raw/nasa_k218b.json` |
| `nasa_exoplanets_transitspec` | NASA Exoplanet Archive TAP (`transitspec`, 400 spectra rows) | JSON → Apache Parquet | `340,236 B` | `b0d7737e4def60d7...` | `data/raw/nasa_transitspec.json` |
| `ligo_gw150914_h1` | GWOSC LIGO Hanford (`H1`, 4096 Hz, 32 s, GPS `1126259447`) | HDF5 | `1,040,781 B` | `c5ea87beced5094b...` | `data/raw/H-H1_GWOSC_4KHZ_R1-1126259447-32.hdf5` |
| `ligo_gw150914_l1` | GWOSC LIGO Livingston (`L1`, 4096 Hz, 32 s, GPS `1126259447`) | HDF5 | `1,007,262 B` | `9d65bde82f7ec035...` | `data/raw/L-L1_GWOSC_4KHZ_R1-1126259447-32.hdf5` |
| `lofar_road_zenodo_meta` | Zenodo Record `8028045` (`ROAD_dataset.h5`, `3.95 GB` remote) | Zenodo JSON + HTTP `Range: bytes=0-511` | `4,403 B` (local meta) | `f87c9be49ee3d25a...` | `data/raw/lofar_road_zenodo.json` |

## Remote Streaming Strategy

- **LOFAR ROAD (`3,949,394,935 B`)**: Verified remotely via Zenodo REST metadata and 512-byte HTTP `Range` request confirming the HDF5 magic header `\x89HDF\r\n\x1a\n` without downloading the 3.95 GB archive.
- **GBT Voyager 1**: Loaded via `h5py` + `hdf5plugin` using frequency-channel index slicing (`lo:hi`), avoiding full-cube memory expansion.
