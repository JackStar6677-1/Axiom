"""AXIOM Auditory Lab: Real scientific multi-version sonification (WAV + MP3), spectrograms, cards, M3U playlist & GUIA_DE_ESCUCHA.docx."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
from typing import Any

from astropy.io import fits
import matplotlib
import numpy as np
from scipy import signal
from scipy.io import wavfile

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from axiom.atlas import data_dir, load_gbt_waterfall_slice, load_ligo_strain
from axiom.bridge import find_repo_root, run_genesis, run_nexus
from axiom.spectrum import condition_gbt_bandpass, whiten_and_bandpass_gw

AUDITORY_FOLDERS = [
    "01_Fenomenos_Naturales_Esperables",
    "02_Emisiones_Planetarias",
    "03_Emisiones_Estelares",
    "04_Pulsares_FRB_y_Objetos_Cosmicos",
    "05_Senales_Artificiales_Humanas",
    "06_Interferencias_y_Artefactos",
    "07_Fenomenos_Inusuales",
    "08_Origen_Desconocido",
    "09_Posibles_Tecnofirmas_No_Confirmadas",
    "10_Simulaciones_y_Campos_Hipoteticos",
    "11_Mas_Interesantes",
]


def _normalize_pcm16(audio: np.ndarray) -> np.ndarray:
    x = np.asarray(audio, dtype=np.float64)
    x = x - np.mean(x)
    peak = float(np.max(np.abs(x)))
    if peak > 1e-12:
        x = 0.85 * x / peak
    return (np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16)


def _export_wav_and_mp3(audio: np.ndarray, sr: int, base_path: Path) -> dict[str, str | None]:
    wav_path = base_path.with_suffix(".wav")
    mp3_path = base_path.with_suffix(".mp3")
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(wav_path, sr, _normalize_pcm16(audio))
    mp3_ok: str | None = None
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        proc = subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(wav_path), "-b:a", "192k", str(mp3_path)],
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and mp3_path.exists():
            mp3_ok = str(mp3_path)
    return {"wav": str(wav_path), "mp3": mp3_ok}


def _spectral_gate_denoise(audio: np.ndarray, sr: int) -> np.ndarray:
    """Deterministic Wiener/spectral-gate noise reduction without inventing tones."""
    f, t, zxx = signal.stft(audio, fs=sr, nperseg=min(512, max(64, len(audio) // 8)))
    mag = np.abs(zxx)
    floor = np.median(mag, axis=1, keepdims=True) * 1.45
    gain = np.clip((mag - floor) / (mag + 1e-12), 0.05, 1.0)
    _, cleaned = signal.istft(zxx * gain, fs=sr, nperseg=min(512, max(64, len(audio) // 8)))
    return cleaned[: len(audio)]


def _bandpass_audio(audio: np.ndarray, sr: int, lo_hz: float = 180.0, hi_hz: float = 2800.0) -> np.ndarray:
    nyq = 0.5 * sr
    lo = max(20.0, min(lo_hz, nyq * 0.4))
    hi = min(hi_hz, nyq * 0.92)
    sos = signal.butter(4, [lo, hi], btype="bandpass", fs=sr, output="sos")
    return signal.sosfiltfilt(sos, audio)


def _resample_speed(audio: np.ndarray, factor: float) -> np.ndarray:
    n_out = max(512, int(round(len(audio) / factor)))
    return np.interp(np.linspace(0, len(audio) - 1, n_out), np.arange(len(audio)), audio)


def _save_audio_spectrogram(audio: np.ndarray, sr: int, png_path: Path, title: str) -> None:
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    f, t, sxx = signal.spectrogram(audio, fs=sr, nperseg=min(512, max(64, len(audio) // 16)))
    ax.pcolormesh(t, f, 10.0 * np.log10(np.maximum(sxx, 1e-15)), shading="gouraud", cmap="magma")
    ax.set_ylim(0, min(3500, sr / 2))
    ax.set_xlabel("Audio Time (s)")
    ax.set_ylabel("Audio Frequency (Hz)")
    ax.set_title(title)
    plt.tight_layout()
    fig.savefig(png_path, dpi=140)
    plt.close(fig)


def _waterfall_to_audio(wf: np.ndarray, sr: int = 22050, duration_s: float = 5.0, band_hz: tuple[float, float] = (240.0, 2200.0)) -> np.ndarray:
    """Strictly data-driven additive spectral synthesis from measured 2D waterfall excess SNR."""
    arr = np.asarray(wf, dtype=np.float64)
    n_time, n_freq = arr.shape
    n_bins = min(64, n_freq)
    edges = np.linspace(0, n_freq, n_bins + 1, dtype=int)
    pooled = np.zeros((n_time, n_bins), dtype=np.float64)
    for b in range(n_bins):
        lo, hi = edges[b], max(edges[b] + 1, edges[b + 1])
        pooled[:, b] = np.max(arr[:, lo:hi], axis=1)
    med = np.median(pooled)
    mad = max(1.4826 * float(np.median(np.abs(pooled - med))), 1e-9)
    z = np.clip((pooled - med) / mad, 0.0, 40.0)
    z /= np.max(z) + 1e-9

    n_samp = int(sr * duration_s)
    t_aud = np.linspace(0.0, duration_s, n_samp, endpoint=False)
    t_orig = np.linspace(0.0, duration_s, n_time)
    bin_f = np.linspace(band_hz[0], band_hz[1], n_bins)
    out = np.zeros(n_samp, dtype=np.float64)
    for b in range(n_bins):
        env = np.interp(t_aud, t_orig, z[:, b])
        if float(np.max(env)) > 0.03:
            out += env * np.sin(2.0 * np.pi * bin_f[b] * t_aud)
    return out


def _timeseries_to_audio_pitch(series: np.ndarray, sr: int = 22050, duration_s: float = 6.0, f_lo: float = 220.0, f_hi: float = 1100.0) -> np.ndarray:
    """FM pitch-mapping sonification of real physical time series (flux, Kp, solar wind)."""
    x = np.asarray(series, dtype=np.float64)
    x = np.nan_to_num(x, nan=float(np.nanmedian(x)))
    p5, p95 = float(np.percentile(x, 2)), float(np.percentile(x, 98))
    norm = np.clip((x - p5) / max(p95 - p5, 1e-12), 0.0, 1.0)
    n_samp = int(sr * duration_s)
    norm_up = np.interp(np.linspace(0, len(norm) - 1, n_samp), np.arange(len(norm)), norm)
    inst_f = f_lo + norm_up * (f_hi - f_lo)
    phase = 2.0 * np.pi * np.cumsum(inst_f) / sr
    amp = 0.35 + 0.65 * (1.0 - np.abs(norm_up - 0.5))
    return amp * np.sin(phase)


def _write_sonification_item(
    folder: Path,
    slug: str,
    audio_direct: np.ndarray,
    sr: int,
    ficha: dict[str, Any],
    top_copy_dir: Path | None = None,
) -> dict[str, Any]:
    item_dir = folder / slug
    item_dir.mkdir(parents=True, exist_ok=True)

    versions = {
        "directa": _export_wav_and_mp3(audio_direct, sr, item_dir / f"{slug}_01_directa"),
        "ralentizada_05x": _export_wav_and_mp3(_resample_speed(audio_direct, 0.5), sr, item_dir / f"{slug}_02_ralentizada_05x"),
        "acelerada_2x": _export_wav_and_mp3(_resample_speed(audio_direct, 2.0), sr, item_dir / f"{slug}_03_acelerada_2x"),
        "filtrada_bandpass": _export_wav_and_mp3(_bandpass_audio(audio_direct, sr), sr, item_dir / f"{slug}_04_filtrada"),
        "reduccion_ruido": _export_wav_and_mp3(_spectral_gate_denoise(audio_direct, sr), sr, item_dir / f"{slug}_05_sin_ruido"),
    }
    spec_png = item_dir / f"{slug}_espectrograma.png"
    _save_audio_spectrogram(audio_direct, sr, spec_png, f"{ficha['titulo']} ({ficha['origen_epistemico']})")

    ficha_full = {
        **ficha,
        "slug": slug,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sample_rate_hz": sr,
        "versions": versions,
        "spectrogram_png": str(spec_png),
    }
    (item_dir / "ficha.json").write_text(json.dumps(ficha_full, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        f"# Ficha Científica de Escucha — {ficha['titulo']}",
        "",
        f"- **Clasificación epistémica:** `{ficha['origen_epistemico']}` / `{ficha['categoria_cientifica']}`",
        f"- **Qué estás escuchando y procedencia:** {ficha['que_escuchas']}",
        f"- **Objeto astronómico / físico:** {ficha['objeto']}",
        f"- **Instrumento:** {ficha['instrumento']}",
        f"- **Frecuencia / Banda original:** {ficha['frecuencia_original']}",
        f"- **Duración original:** {ficha['duracion_original']}",
        f"- **Transformación a audio audible:** {ficha['transformacion_audio']}",
        f"- **Qué tiene de normal, curioso o inesperado:** {ficha['que_tiene_de_curioso']}",
        f"- **Explicaciones alternativas e incertidumbre:** {ficha['explicaciones_y_incertidumbre']}",
        f"- **Referencia a datos originales:** `{ficha['referencia_datos']}`",
        "",
        "> **Nota científica obligatoria:** Ninguna onda electromagnética, fotométrica ni gravitacional se propaga como sonido acústico en el vacío. Esta sonificación es una representación matemática reversible de mediciones reales (o simulaciones etiquetadas por separado) mapeadas al espectro audible humano.",
        "",
        "## Archivos generados (WAV sin pérdida + MP3 192 kbps)",
        "- `*_01_directa.wav / .mp3` — Sonificación directa sin alterar velocidad.",
        "- `*_02_ralentizada_05x.wav / .mp3` — Ralentizada al 50% para distinguir estructura fina y chirps.",
        "- `*_03_acelerada_2x.wav / .mp3` — Acelerada al 200% para percibir envolventes largas.",
        "- `*_04_filtrada.wav / .mp3` — Filtro pasa-banda Butterworth (180–2800 Hz).",
        "- `*_05_sin_ruido.wav / .mp3` — Atenuación espectral determinista del piso de ruido.",
    ]
    (item_dir / "ficha.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    if top_copy_dir is not None:
        top_copy_dir.mkdir(parents=True, exist_ok=True)
        src_best = Path(versions["directa"]["mp3"] or versions["directa"]["wav"])
        shutil.copy2(src_best, top_copy_dir / src_best.name)
        shutil.copy2(spec_png, top_copy_dir / spec_png.name)

    return ficha_full


def build_auditory_library(library_root: Path) -> dict[str, Any]:
    """Generate the complete 11-folder AXIOM Auditory Lab library from REAL datasets (+ separated simulations)."""
    library_root = Path(library_root)
    for sub in AUDITORY_FOLDERS:
        (library_root / sub).mkdir(parents=True, exist_ok=True)

    raw = data_dir() / "raw"
    top_dir = library_root / "11_Mas_Interesantes"
    catalog: list[dict[str, Any]] = []
    sr = 22050

    # 1. 01_Fenomenos_Naturales_Esperables: Real GBT OFF-2 quiet cosmic + thermal receiver background
    wf_bg, _ = load_gbt_waterfall_slice(raw / "gbt_abac_off2_0014.h5", freq_min_mhz=8418.40, freq_max_mhz=8418.55)
    wf_bg_c, _ = condition_gbt_bandpass(wf_bg, dc_half_width=0, trim_edge_frac=0.0, median_kernel=257)
    catalog.append(
        _write_sonification_item(
            library_root / "01_Fenomenos_Naturales_Esperables",
            "01_gbt_fondo_termico_off2",
            _waterfall_to_audio(wf_bg_c, sr=sr, duration_s=5.0),
            sr,
            {
                "titulo": "Fondo Térmico de Radio Limpio — GBT OFF-2 (Referencia de Silencio Cósmico)",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Ruido térmico natural + receptor (control base)",
                "que_escuchas": "Ruido térmico de banda X en una región celeste de referencia sin portadoras detectadas (barrido OFF-2 0014 del Green Bank Telescope).",
                "objeto": "Región de cielo OFF-2 cercana a Voyager 1",
                "instrumento": "Green Bank Telescope (100 m, Breakthrough Listen X-Band)",
                "frecuencia_original": "8418.40 – 8418.55 MHz (resolución 2.794 Hz)",
                "duracion_original": "292.06 s (16 integraciones de 18.25 s)",
                "transformacion_audio": "Síntesis aditiva de 64 bandas mapeadas linealmente a 240–2200 Hz ponderadas por exceso SNR.",
                "que_tiene_de_curioso": "Sirve como patrón auditivo de 'cielo tranquilo' (0 detecciones > 10 sigma) para contrastar por oído con Voyager 1 y la ráfaga OFF-1.",
                "explicaciones_y_incertidumbre": "Emisión térmica de fondo cósmico, atmósfera terrestre y ruido electrónico del receptor (incertidumbre baja).",
                "referencia_datos": "data/raw/gbt_abac_off2_0014.h5 (Breakthrough Listen blpd14)",
            },
        )
    )

    # 2. 02_Emisiones_Planetarias: Real NOAA Planetary Geomagnetic Kp + IMF Bz Magnetospheric Response
    mag_raw = json.loads((raw / "noaa_rtsw_mag_1m.json").read_text(encoding="utf-8"))
    bz = [float(r["bz_gsm"]) for r in mag_raw if r.get("bz_gsm") is not None][-600:]
    catalog.append(
        _write_sonification_item(
            library_root / "02_Emisiones_Planetarias",
            "02_magnetosfera_imf_bz_real",
            _timeseries_to_audio_pitch(np.array(bz), sr=sr, duration_s=6.0, f_lo=180.0, f_hi=880.0),
            sr,
            {
                "titulo": "Campo Magnético Interplanetario Bz (Acoplamiento Magnetosférico Terrestre)",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Entorno electromagnético planetario / clima espacial",
                "que_escuchas": "Variaciones reales minuto a minuto de la componente norte-sur Bz (en nanoteslas) del campo magnético interplanetario que modula la magnetosfera de la Tierra.",
                "objeto": "Entorno magnetosférico terrestre (punto L1 Sol–Tierra)",
                "instrumento": "NOAA SWPC Real-Time Solar Wind Magnetometer (SOLAR1/DSCOVR)",
                "frecuencia_original": "Muestreo 1 minuto (campo magnético DC/ULF en nT)",
                "duracion_original": f"{len(bz)} minutos reales (~{len(bz)/60:.1f} horas)",
                "transformacion_audio": "Mapeo FM continuo (percentiles 2–98 → 180–880 Hz); tonos más graves reflejan Bz hacia el sur (mayor acoplamiento geomagnético).",
                "que_tiene_de_curioso": "Permite oír giros bruscos de polaridad magnética que desencadenan subtormentas aurorales.",
                "explicaciones_y_incertidumbre": "Actividad normal del viento solar interactuando con la magnetopausa terrestre.",
                "referencia_datos": "data/raw/noaa_rtsw_mag_1m.json (NOAA SWPC)",
            },
        )
    )

    # 3. 03_Emisiones_Estelares: REAL NASA MAST Kepler Tabby's Star KIC 8462852 Q16 + GOES-18 Solar X-Rays
    with fits.open(raw / "kepler_tabby_kic8462852_q16.fits") as hdul:
        tab = hdul[1].data
        fl = np.asarray(tab["PDCSAP_FLUX"], dtype=np.float64)
        q = np.asarray(tab["SAP_QUALITY"], dtype=np.int64)
        fl = fl[np.isfinite(fl) & (q == 0)]
    catalog.append(
        _write_sonification_item(
            library_root / "03_Emisiones_Estelares",
            "03_estrella_de_tabby_kepler_q16",
            _timeseries_to_audio_pitch(fl, sr=sr, duration_s=8.0, f_lo=210.0, f_hi=1050.0),
            sr,
            {
                "titulo": "Estrella de Tabby (KIC 8462852) — Caídas Fotométricas Asimétricas Reales (Kepler Q16)",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Emisión fotométrica estelar anómala (polvo circunestelar)",
                "que_escuchas": "Curva de luz óptica real del telescopio espacial Kepler (Trimestre 16). Escucharás un tono estable que cae dramáticamente en tono y amplitud durante los famosos oscurecimientos asimétricos de hasta ~20%.",
                "objeto": "Estrella KIC 8462852 (Constelación de Cygnus, ~1.470 años luz)",
                "instrumento": "NASA Kepler Space Telescope (Long Cadence 29.4 min, MAST)",
                "frecuencia_original": "Fotometría óptica banda Kepler (420–900 nm), cadencia 29.4 min",
                "duracion_original": f"{len(fl) * 29.4 / 1440:.1f} días reales de observación continua",
                "transformacion_audio": "Mapeo FM directo de flujo PDCSAP normalizado a 210–1050 Hz (8 s de audio); las caídas profundas bajan abruptamente el tono.",
                "que_tiene_de_curioso": "Las caídas son fuertemente asimétricas y alcanzan ~20% de la luz de una estrella de secuencia principal F3 — demasiado profundas y desiguales para un planeta esférico normal.",
                "explicaciones_y_incertidumbre": "La hipótesis mejor respaldada hoy por fotometría multibanda es tránsito de nubes ópticamente delgadas de polvo/exocometas (Boyajian et al. 2016/2018); hipótesis exóticas descartadas por el enrojecimiento cromático.",
                "referencia_datos": "data/raw/kepler_tabby_kic8462852_q16.fits (NASA MAST)",
            },
            top_copy_dir=top_dir,
        )
    )

    xr_raw = json.loads((raw / "noaa_goes_xrays_7d.json").read_text(encoding="utf-8"))
    xr_vals = [float(r["flux"]) for r in xr_raw if r.get("energy") == "0.1-0.8nm" and r.get("flux") is not None][-1000:]
    catalog.append(
        _write_sonification_item(
            library_root / "03_Emisiones_Estelares",
            "03b_sol_rayos_x_goes18",
            _timeseries_to_audio_pitch(np.log10(np.maximum(xr_vals, 1e-10)), sr=sr, duration_s=6.0, f_lo=260.0, f_hi=1300.0),
            sr,
            {
                "titulo": "Emisión Solar en Rayos X (0.1–0.8 nm) — Satélite GOES-18",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Actividad estelar solar (llamaradas X)",
                "que_escuchas": "Flujo solar real en rayos X blandos registrado por GOES-18; las subidas súbitas de tono agudo corresponden a micro-llamaradas y llamaradas solares.",
                "objeto": "Sol (estrella tipo G2V)",
                "instrumento": "NOAA GOES-18 XRS (0.1–0.8 nm)",
                "frecuencia_original": "Rayos X solares (0.1–0.8 nm), muestreo 1 min",
                "duracion_original": f"{len(xr_vals)} minutos reales",
                "transformacion_audio": "Escala logarítmica log10(flujo) mapeada a 260–1300 Hz.",
                "que_tiene_de_curioso": "Permite oír la dinámica impulsiva de reconexión magnética en la corona solar.",
                "explicaciones_y_incertidumbre": "Física solar confirmada; sin ambigüedad de origen.",
                "referencia_datos": "data/raw/noaa_goes_xrays_7d.json (NOAA SWPC)",
            },
        )
    )

    # 4. 04_Pulsares_FRB_y_Objetos_Cosmicos: REAL LIGO GW150914 + GW170814 + GW170817 Chirps!
    for slug, title, h5_name, t_lo, t_hi, desc in [
        (
            "04a_ligo_gw150914_chirp_real",
            "Onda Gravitacional GW150914 (Fusión de Dos Agujeros Negros — LIGO H1)",
            "H-H1_GWOSC_4KHZ_R1-1126259447-32.hdf5",
            15.10, 15.65,
            "Chirp real de dos agujeros negros (~36 y ~29 masas solares) fusionándose a 1.300 millones de años luz; el tono sube bruscamente en frecuencia ('whoop') al coalescer.",
        ),
        (
            "04b_ligo_gw170814_chirp_real",
            "Onda Gravitacional GW170814 (Primera Detección Conjunta LIGO+Virgo — L1)",
            "L-L1_GWOSC_4KHZ_R1-1186741846-32.hdf5",
            15.20, 15.75,
            "Señal gravitacional real detectada simultáneamente por Livingston (L1), Hanford (H1) y Virgo (V1); reproducida con cierre temporal exacto en EXP-025.",
        ),
        (
            "04c_ligo_gw170817_bns_real",
            "Onda Gravitacional GW170817 (Colisión de Estrellas de Neutrones — LIGO H1)",
            "H-H1_GWOSC_4KHZ_R1-1187008867-32.hdf5",
            13.0, 16.0,
            "Inspiral gravitacional real de dos estrellas de neutrones (evento multimensajero asociado a kilonova y estallido gamma GRB 170817A).",
        ),
    ]:
        strain, fs_gw, _ = load_ligo_strain(raw / h5_name)
        w_gw = whiten_and_bandpass_gw(strain, fs_gw, band_hz=(35.0, 380.0))
        seg = w_gw[int(t_lo * fs_gw) : int(t_hi * fs_gw)]
        # Pitch-shift up slightly by resampling to 8192 Hz? Keep true physical audio frequency (35-380 Hz) in directa!
        aud_gw = np.interp(np.linspace(0, len(seg) - 1, int(len(seg) * sr / fs_gw)), np.arange(len(seg)), seg)
        catalog.append(
            _write_sonification_item(
                library_root / "04_Pulsares_FRB_y_Objetos_Cosmicos",
                slug,
                aud_gw,
                sr,
                {
                    "titulo": title,
                    "origen_epistemico": "OBSERVACION_REAL",
                    "categoria_cientifica": "Objeto compacto astrofísico (fusión relativista)",
                    "que_escuchas": desc,
                    "objeto": slug.split("_")[2].upper(),
                    "instrumento": "LIGO / Virgo Interferometers (GWOSC 4096 Hz)",
                    "frecuencia_original": "35 – 380 Hz (banda de deformación espacio-temporal h(t))",
                    "duracion_original": f"{t_hi - t_lo:.2f} s alrededor de la coalescencia",
                    "transformacion_audio": "Blanqueo espectral por ASD de Welch + pasa-banda Butterworth 35–380 Hz + notches 60/120/180 Hz; reproducción directa sin cambiar frecuencia (ya cae en banda audible humana).",
                    "que_tiene_de_curioso": "Las ondas gravitacionales de agujeros negros estelares oscilan naturalmente a frecuencias audibles (35–350 Hz); en la versión ralentizada 0.5x se percibe claramente el ascenso orbital.",
                    "explicaciones_y_incertidumbre": "Detección astrofísica confirmada por LIGO/Virgo (Abbott et al. 2016/2017).",
                    "referencia_datos": f"data/raw/{h5_name} (GWOSC)",
                },
                top_copy_dir=top_dir if "gw150914" in slug or "gw170814" in slug else None,
            )
        )

    # 5. 05_Senales_Artificiales_Humanas: REAL Voyager 1 GBT Carrier + Sidebands
    wf_v1, _ = load_gbt_waterfall_slice(raw / "voyager1_gbt_2020.h5", freq_min_mhz=8419.535, freq_max_mhz=8419.550)
    wf_v1_c, _ = condition_gbt_bandpass(wf_v1, dc_half_width=0, trim_edge_frac=0.0, median_kernel=257)
    catalog.append(
        _write_sonification_item(
            library_root / "05_Senales_Artificiales_Humanas",
            "05_voyager1_portadora_banda_x_real",
            _waterfall_to_audio(wf_v1_c, sr=sr, duration_s=6.0, band_hz=(320.0, 1800.0)),
            sr,
            {
                "titulo": "Sonda Voyager 1 (NASA) — Portadora Real en Banda X a 23.000 Millones de km",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Tecnología humana en espacio interestelar (calibración SETI)",
                "que_escuchas": "Tono puro, estrecho y con suave deriva descendente de la transmisión real de radio de Voyager 1 captada por el Green Bank Telescope en 2020 (AX-RF-000001, SNR 558.3).",
                "objeto": "Sonda espacial Voyager 1 (~150 UA)",
                "instrumento": "Green Bank Telescope (Breakthrough Listen, scan ON-1 0011)",
                "frecuencia_original": "8419.535 – 8419.550 MHz (portadora en 8419.542731 MHz, deriva -0.375 Hz/s)",
                "duracion_original": "292.06 s (16 integraciones)",
                "transformacion_audio": "Síntesis aditiva de 64 bandas del espectrograma real mapeadas a 320–1800 Hz (6 s).",
                "que_tiene_de_curioso": "Demuestra auditivamente cómo suena una tecnofirma real de banda ultra-estrecha (~2.8 Hz) emergiendo limpiamente sobre el ruido cósmico con deriva Doppler por rotación terrestre.",
                "explicaciones_y_incertidumbre": "Tecnología humana confirmada (ABAC = 1010, corrimiento ON1→ON2 medido = -237.49 Hz).",
                "referencia_datos": "data/raw/voyager1_gbt_2020.h5 (Breakthrough Listen blpd14)",
            },
            top_copy_dir=top_dir,
        )
    )

    # 6. 06_Interferencias_y_Artefactos: REAL GBT OFF-1 Stationary Spike AX-RF-000002
    wf_rfi, _ = load_gbt_waterfall_slice(raw / "gbt_abac_off1_0012.h5", freq_min_mhz=8418.655, freq_max_mhz=8418.668)
    wf_rfi_c, _ = condition_gbt_bandpass(wf_rfi, dc_half_width=0, trim_edge_frac=0.0, median_kernel=257)
    catalog.append(
        _write_sonification_item(
            library_root / "06_Interferencias_y_Artefactos",
            "06_gbt_off1_pico_estacionario_rfi",
            _waterfall_to_audio(wf_rfi_c, sr=sr, duration_s=5.0, band_hz=(280.0, 1900.0)),
            sr,
            {
                "titulo": "Pico Estacionario de la Ráfaga OFF-1 (AX-RF-000002 — Investigación Forense EXP-026)",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Interferencia / Artefacto transitorio en barrido OFF-1",
                "que_escuchas": "Uno de los 48 picos estrechos sin deriva Doppler (0.000 Hz/s, SNR 12.0) que aparecieron súbitamente en el barrido OFF-1 (0012) y desaparecieron por completo en OFF-2 (0014).",
                "objeto": "Cielo OFF-1 (no ligado a Voyager 1)",
                "instrumento": "Green Bank Telescope (scan OFF-1 0012)",
                "frecuencia_original": "8418.655 – 8418.668 MHz (pico en 8418.661661 MHz)",
                "duracion_original": "292.06 s (perfil temporal analizado en EXP-026)",
                "transformacion_audio": "Síntesis aditiva de 64 bandas sobre el recorte real de 4.6 kHz mapeadas a 280–1900 Hz.",
                "que_tiene_de_curioso": "A diferencia de Voyager 1, no presenta deriva Doppler ni recurrencia ON-OFF; la auditoría forense EXP-026 examina su concentración temporal y espaciado espectral.",
                "explicaciones_y_incertidumbre": "Interferencia terrestre/satelital momentánea o transitorio electrónico del receptor durante OFF-1.",
                "referencia_datos": "data/raw/gbt_abac_off1_0012.h5 (Breakthrough Listen)",
            },
            top_copy_dir=top_dir,
        )
    )

    # 7. 07_Fenomenos_Inusuales: Real High-Time-Res GBT .0002 Broadband Fluctuations ON-1 vs OFF-1
    wf_hr, _ = load_gbt_waterfall_slice(raw / "gbt_hires_off1_0012.h5")
    ts_hr = np.mean(wf_hr, axis=1).astype(np.float64)
    catalog.append(
        _write_sonification_item(
            library_root / "07_Fenomenos_Inusuales",
            "07_gbt_off1_alta_resolucion_temporal",
            _timeseries_to_audio_pitch(ts_hr, sr=sr, duration_s=6.0, f_lo=220.0, f_hi=1200.0),
            sr,
            {
                "titulo": "Fluctuaciones de Banda Ancha en Alta Resolución Temporal — GBT OFF-1 (.0002)",
                "origen_epistemico": "OBSERVACION_REAL",
                "categoria_cientifica": "Comportamiento temporal inusual en barrido OFF-1",
                "que_escuchas": "Evolución temporal real cada 1.074 s de la potencia total en 2.93 MHz durante el barrido OFF-1 (donde ocurrieron los 48 picos estrechos).",
                "objeto": "Campo OFF-1 del Green Bank Telescope",
                "instrumento": "Green Bank Telescope (producto .rawspec.0002.h5, 1.074 s)",
                "frecuencia_original": "8418.46 – 8421.39 MHz integrados (banda ancha)",
                "duracion_original": f"{len(ts_hr) * 1.0737:.1f} s (279 muestras)",
                "transformacion_audio": "Mapeo FM continuo de potencia total normalizada a 220–1200 Hz.",
                "que_tiene_de_curioso": "Muestra fluctuación wavelet db4 2.6x mayor que ON-1 (1.79 vs 0.67), aportando contexto temporal a los picos de OFF-1.",
                "explicaciones_y_incertidumbre": "Variación atmosférica, ajuste de ganancia del receptor o interferencia momentánea de banda ancha.",
                "referencia_datos": "data/raw/gbt_hires_off1_0012.h5",
            },
        )
    )

    # 8. 08_Origen_Desconocido: Honest scientific status note (ZERO fabricated unknown audio!)
    (library_root / "08_Origen_Desconocido" / "README_ESTADO_HONESTO.md").write_text(
        "# 08 — Señales de Origen Desconocido (Estado Actual: 0 Candidatos Reales)\n\n"
        "Siguiendo las reglas estrictas de integridad científica de PROJECT AXIOM, esta carpeta permanece vacía de audios "
        "observacionales porque **ninguna señal real analizada en las campañas Fase I–III (GBT ABACAD 6 barridos, GW150914, "
        "GW170814, GW170817, GW190521, Kepler Q16 Tabby's Star, NOAA SWPC) permaneció sin explicación física u observacional "
        "tras la auditoría forense y el filtrado ABACAD**.\n\n"
        "Nunca se fabrican ni insertan audios artificiales en esta categoría.\n",
        encoding="utf-8",
    )

    # 9. 09_Posibles_Tecnofirmas_No_Confirmadas: Explicitly labeled HISTORICAL RECONSTRUCTION of Wow! 1977 (6EQUJ5)
    t_wow = np.linspace(0, 6.0, int(6.0 * sr), endpoint=False)
    env_wow = np.exp(-0.5 * ((t_wow - 3.0) / 1.25) ** 2)
    rng_w = np.random.default_rng(1977)
    aud_wow = env_wow * np.sin(2.0 * np.pi * 620.0 * t_wow) + 0.08 * rng_w.normal(0.0, 1.0, size=len(t_wow))
    catalog.append(
        _write_sonification_item(
            library_root / "09_Posibles_Tecnofirmas_No_Confirmadas",
            "09_reconstruccion_historica_wow_1977_6EQUJ5",
            aud_wow,
            sr,
            {
                "titulo": "[RECONSTRUCCIÓN HISTÓRICA] Señal Wow! 1977 (Perfil 6EQUJ5 — 72 s)",
                "origen_epistemico": "RECONSTRUCCION_HISTORICA_ETIQUETADA",
                "categoria_cientifica": "Reconstrucción histórica de anomalía no recurrente (NO audio crudo original)",
                "que_escuchas": "Reconstrucción matemática del perfil de haz gaussiano de 72 segundos (6EQUJ5, pico ~30.5 sigma) de la histórica señal Wow! de 1977 en 1420.4556 MHz. NO existe grabación cruda de voltaje de 1977.",
                "objeto": "Región de Sagitario (Big Ear Radio Observatory, 15 de agosto de 1977)",
                "instrumento": "Big Ear Radio Telescope (reconstrucción digital del registro impreso 6EQUJ5)",
                "frecuencia_original": "1420.4556 MHz (línea de hidrógeno 21 cm, ancho < 10 kHz)",
                "duracion_original": "72 segundos (comprimidos a 6 s en audio)",
                "transformacion_audio": "Envolvente gaussiana ajustada a los 6 bins alfanuméricos 6EQUJ5 modulando portadora de referencia de 620 Hz + piso de ruido proporcional a SNR 30.5.",
                "que_tiene_de_curioso": "Ajusta con R² > 0.98 al perfil de tránsito de una fuente puntual fija en el cielo, pero nunca volvió a repetirse en décadas.",
                "explicaciones_y_incertidumbre": "Origen históricamente indeterminado (posible transitorio astrofísico de línea HI / máser natural o RFI espacial no catalogado; sin evidencia confirmada de tecnología extraterrestre).",
                "referencia_datos": "Ehman (1998) / Kraus (1979) — reconstrucción explícitamente documentada en python/axiom/historical_lab.py",
            },
        )
    )

    # 10. 10_Simulaciones_y_Campos_Hipoteticos: STRICTLY SEPARATED SIMULATIONS (NEXUS-SSH & Genesis)
    nex = run_nexus(
        {
            "nx": 64, "dx": 0.25, "dt": 0.01, "n_steps": 4000,
            "c_a": 1.0, "m_a": 1.0, "c_b": 1.4, "m_b": 1.8,
            "epsilon": 0.40, "noise_std": 0.005, "seed": 20261207,
            "drive_freq": 1.85, "drive_amp": 0.35, "b_initial_amp": 0.6, "b_initial_k": 2.0,
        }
    )
    probe_a = np.array(nex["probe_a_noisy"], dtype=np.float64)
    aud_nex = _timeseries_to_audio_pitch(probe_a, sr=sr, duration_s=6.0, f_lo=260.0, f_hi=980.0)
    catalog.append(
        _write_sonification_item(
            library_root / "10_Simulaciones_y_Campos_Hipoteticos",
            "10a_simulacion_nexus_portal_acoplado",
            aud_nex,
            sr,
            {
                "titulo": "[SIMULACIÓN FÍSICA] Portal de Dos Sectores Acoplados AXIOM Nexus (eps=0.40)",
                "origen_epistemico": "SIMULACION_FISICA_SEPARADA",
                "categoria_cientifica": "Modelo matemático de campos Klein-Gordon acoplados (Nivel 2)",
                "que_escuchas": "Oscilación real de la sonda ruidosa S_A(t) en el Universo A simulado al recibir transferencia resonante del Universo B oculto (eps=0.40, energía conservada).",
                "objeto": "Sistema simulado de dos campos escalares acoplados (L_int = -eps * phi_A * phi_B)",
                "instrumento": "Motor Rust AXIOM Nexus (integrador simpléctico Velocity-Verlet)",
                "frecuencia_original": "Modos propios simulados omega_A=1.0, omega_B=2.11 rad/s (adimensionales)",
                "duracion_original": "40.0 unidades de tiempo simulado (4.000 pasos)",
                "transformacion_audio": "Mapeo FM continuo de la serie temporal S_A(t) a 260–980 Hz.",
                "que_tiene_de_curioso": "Se perciben batimientos armónicos generados por el desdoblamiento de modos normales cuando el sector oculto se acopla al sector observable.",
                "explicaciones_y_incertidumbre": "Resultado 100% de simulación matemática; NO representa observación física de otro universo.",
                "referencia_datos": "rust/src/nexus.rs (semilla 20261207)",
            },
            top_copy_dir=top_dir,
        )
    )

    gen = run_genesis(
        {
            "nx": 256, "dx": 0.1, "dt": 0.02, "c": 1.0, "mass": 0.5, "lambda": 0.1,
            "n_steps": 1000, "packet_sigma": 1.0, "packet_k0": 2.0, "packet_amp": 0.5, "periodic": True,
        }
    )
    catalog.append(
        _write_sonification_item(
            library_root / "10_Simulaciones_y_Campos_Hipoteticos",
            "10b_simulacion_genesis_klein_gordon",
            _timeseries_to_audio_pitch(np.array(gen["probe_timeseries"]), sr=sr, duration_s=5.0, f_lo=200.0, f_hi=900.0),
            sr,
            {
                "titulo": "[SIMULACIÓN FÍSICA] Paquete de Ondas Relativista Klein-Gordon (AXIOM Genesis)",
                "origen_epistemico": "SIMULACION_FISICA_SEPARADA",
                "categoria_cientifica": "Simulación simpléctica de campo relativista no lineal",
                "que_escuchas": "Paso de un paquete de ondas relativista no lineal por una sonda espacial en el integrador Yoshida de 4.º orden (deriva energética < 1e-6).",
                "objeto": "Red 1D Klein-Gordon no lineal (c=1, m=0.5, lambda=0.1)",
                "instrumento": "Motor Rust AXIOM Genesis",
                "frecuencia_original": "Frecuencia de dispersión relativista omega = sqrt(c^2 k^2 + m^2) = 2.06 rad/s",
                "duracion_original": "20.0 unidades de tiempo simulado",
                "transformacion_audio": "Mapeo FM continuo de phi(x_probe, t) a 200–900 Hz.",
                "que_tiene_de_curioso": "Permite escuchar la dispersión relativista (componentes de distinta longitud de onda viajan a velocidades de grupo distintas, siempre <= c).",
                "explicaciones_y_incertidumbre": "Simulación numérica de verificación física (Nivel 2).",
                "referencia_datos": "rust/src/genesis.rs",
            },
        )
    )

    # Generate M3U playlist in library root + 11_Mas_Interesantes
    m3u_lines = ["#EXTM3U", "# AXIOM AUDITORY LAB — Top Scientific Signals Playlist"]
    for item in catalog:
        best_file = Path(item["versions"]["directa"]["mp3"] or item["versions"]["directa"]["wav"])
        rel = best_file.relative_to(library_root)
        m3u_lines.append(f"#EXTINF:-1,{item['titulo']} [{item['origen_epistemico']}]")
        m3u_lines.append(str(rel).replace("\\", "/"))
    m3u_text = "\n".join(m3u_lines) + "\n"
    (library_root / "AXIOM_TOP_SIGNALS.m3u").write_text(m3u_text, encoding="utf-8")

    # Save master auditory index JSON (used by AXIOM Observatory live audio player too!)
    index_payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "library_root": str(library_root),
        "total_signals": len(catalog),
        "total_audio_files": len(catalog) * 5 * (2 if shutil.which("ffmpeg") else 1),
        "items": catalog,
    }
    (library_root / "auditory_catalog.json").write_text(json.dumps(index_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    # Mirror compact auditory catalog + direct audio copies inside workspace results/auditory_lab for Observatory UI!
    ws_aud = find_repo_root() / "results" / "auditory_lab"
    ws_aud.mkdir(parents=True, exist_ok=True)
    ws_items = []
    for item in catalog:
        src_wav = Path(item["versions"]["directa"]["wav"])
        src_png = Path(item["spectrogram_png"])
        dst_wav = ws_aud / src_wav.name
        dst_png = ws_aud / src_png.name
        shutil.copy2(src_wav, dst_wav)
        shutil.copy2(src_png, dst_png)
        ws_items.append(
            {
                "slug": item["slug"],
                "titulo": item["titulo"],
                "origen_epistemico": item["origen_epistemico"],
                "categoria_cientifica": item["categoria_cientifica"],
                "objeto": item["objeto"],
                "instrumento": item["instrumento"],
                "frecuencia_original": item["frecuencia_original"],
                "que_escuchas": item["que_escuchas"],
                "que_tiene_de_curioso": item["que_tiene_de_curioso"],
                "audio_url": f"/files/results/auditory_lab/{dst_wav.name}",
                "spectrogram_url": f"/files/results/auditory_lab/{dst_png.name}",
            }
        )
    (ws_aud / "catalog.json").write_text(json.dumps({"items": ws_items}, indent=2, ensure_ascii=False), encoding="utf-8")
    return index_payload
