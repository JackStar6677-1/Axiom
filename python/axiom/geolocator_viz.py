"""AXIOM GEOLOCATOR Visualizations & Desktop Export (`12_GEOLOCALIZACION/`).

Generates publication-grade figures, self-contained interactive HTML5 visualizations
(Sky Map, Earth Geographic Map, 3D Orbital Reconstruction), CSV catalogs, Markdown
chronology & hypothesis reports, and the formal Spanish Word report `INVESTIGACION_OFF1.docx`.
"""

from __future__ import annotations

import csv
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches, Pt, RGBColor

from axiom.bridge import find_repo_root


def _json_safe(obj: Any, **kwargs: Any) -> str:
    return json.dumps(obj, default=lambda o: o.item() if hasattr(o, "item") else str(o), **kwargs)


def generate_forensics_figure(summary: dict[str, Any], out_png: Path) -> Path:
    """Create 4-panel measured scientific summary plot for EXP-051 (AX-RF-OFF1-BURST)."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.0), dpi=180)
    fig.patch.set_facecolor("#0B1120")

    def _style(ax: Any, title: str, xl: str, yl: str) -> None:
        ax.set_facecolor("#111827")
        ax.set_title(title, color="#F8FAFC", fontsize=10.5, fontweight="bold", pad=8)
        ax.set_xlabel(xl, color="#CBD5E1", fontsize=9)
        ax.set_ylabel(yl, color="#CBD5E1", fontsize=9)
        ax.tick_params(colors="#94A3B8", labelsize=8)
        ax.grid(True, color="#1E293B", linestyle="--", alpha=0.7)
        for sp in ax.spines.values():
            sp.set_color("#334155")

    # Panel A: 6-scan continuous broadband power timeline (22:13 - 22:45 UTC)
    ax = axes[0, 0]
    tl = summary["continuum_and_forensics"]["continuum_6scan_timeline"]
    scan_colors = {
        "ON1_0011": "#38BDF8",
        "OFF1_0012": "#F43F5E",
        "ON2_0013": "#F59E0B",
        "OFF2_0014": "#A855F7",
        "ON3_0015": "#10B981",
        "OFF3_0016": "#94A3B8",
    }
    for sc in ("ON1_0011", "OFF1_0012", "ON2_0013", "OFF2_0014", "ON3_0015", "OFF3_0016"):
        pts = [p for p in tl if p["scan"] == sc]
        if pts:
            ax.plot(
                [p["minutes_since_on1"] for p in pts],
                [p["power_ratio_vs_on1"] for p in pts],
                marker="o",
                markersize=3.5,
                linewidth=2.0,
                color=scan_colors[sc],
                label=sc.replace("_", " "),
            )
    ax.axhline(1.0, color="#64748B", linestyle=":", linewidth=1)
    ax.annotate(
        "Peak 3.80x\n(22:23:22 UTC)\nRain 2.0 mm/h",
        xy=(9.44, 3.80),
        xytext=(13.5, 3.35),
        color="#FDA4AF",
        fontsize=8,
        fontweight="bold",
        arrowprops={"arrowstyle": "->", "color": "#F43F5E", "lw": 1.2},
    )
    ax.legend(fontsize=7.2, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0", ncol=2)
    _style(ax, "A. Continuous 6-Scan Broadband Power (22:13–22:45 UTC)", "Minutes since ON-1 start (22:13:56 UTC)", "Broadband Median Power / ON-1")

    # Panel B: BLP23 GUPPI RAW 187.5 MHz spectral flatness & polarization ratio stability
    ax = axes[0, 1]
    wb = summary["blp23_raw_polarimetry"]["wideband_187_5mhz_flatness"]
    freqs = [w["freq_mhz"] for w in wb]
    incs = [w["increase_pct"] for w in wb]
    pr_chg = [abs(w["PR_PL_rel_change_pct"]) for w in wb]
    ax.bar(freqs, incs, width=18, color="#38BDF8", alpha=0.85, label="Broadband surge (%) 0012.0011 vs 0012.0000")
    ax.axhline(sum(incs) / max(1, len(incs)), color="#FBBF24", linestyle="--", linewidth=1.3, label=f"Mean +{sum(incs)/len(incs):.1f}% across 187.5 MHz")
    ax2 = ax.twinx()
    ax2.plot(freqs, pr_chg, color="#34D399", marker="s", linewidth=2.0, label="|Δ(P_R/P_L)| (%) [Unpolarized < 2%]")
    ax2.set_ylabel("|Δ(P_R/P_L)| Instrumental Ratio Shift (%)", color="#34D399", fontsize=8.5)
    ax2.set_ylim(0, 15)
    ax2.tick_params(colors="#34D399", labelsize=8)
    ax.set_ylim(0, 310)
    ax.legend(loc="upper left", fontsize=7.2, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0")
    ax2.legend(loc="lower right", fontsize=7.2, facecolor="#0F172A", edgecolor="#334155", labelcolor="#34D399")
    _style(ax, "B. GUPPI RAW Dual-Pol Flatness Across 187.5 MHz (BLP23)", "Coarse Channel Center Frequency (MHz)", "Broadband Power Surge (%)")

    # Panel C: Decisive time-row variance normalization control (OFF-1 vs Voyager 1)
    ax = axes[1, 0]
    tn = summary["continuum_and_forensics"]["time_normalized_narrowband_control"]
    cats = ["OFF-1 Raw\n(Phase III EXP-026)", "OFF-1 Time-Norm\n(>=6σ, 943k ch)", "ON-1 Voyager 1\nTime-Norm (>=10σ)"]
    vals = [79, tn["OFF1_0012"]["channels_ge_6sigma"], tn["ON1_0011_VOYAGER1_CONTROL"]["channels_ge_10sigma"]]
    cols = ["#F43F5E", "#10B981", "#38BDF8"]
    bars = ax.bar(cats, vals, color=cols, width=0.52)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2.0, v + 2.0, f"{v}", ha="center", color="#F8FAFC", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 95)
    ax.text(
        1.0,
        42,
        f"OFF-1 max SNR = {tn['OFF1_0012']['max_zero_drift_snr']:.2f}σ\n(Pure Gaussian tail;\n0 real narrowband hits)",
        ha="center",
        color="#6EE7B7",
        fontsize=8.5,
        bbox={"facecolor": "#052E16", "edgecolor": "#10B981", "boxstyle": "round,pad=0.4"},
    )
    _style(ax, "C. Control Test: Time-Row Variance Normalization", "Pipeline Stage / Scan", "Detected Narrowband Hits / Channels")

    # Panel D: Historical July 2020 SGP4 Satellites + ERA5 Rain at Green Bank WV
    ax = axes[1, 1]
    sats = summary["historical_satellites_july2020"]["candidates"][:10]
    s_names = [s["name"][:18] for s in sats]
    s_seps = [s["min_sep_from_off1_deg"] for s in sats]
    s_cols = ["#F59E0B" if s["orbit_regime"] == "LEO" else "#818CF8" for s in sats]
    y_pos = list(range(len(s_names)))
    ax.barh(y_pos, s_seps, color=s_cols, alpha=0.88)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(s_names, fontsize=7.5)
    ax.invert_yaxis()
    ax.axvline(0.022, color="#F43F5E", linestyle="--", linewidth=1.5, label="GBT FWHM Beam (0.022 deg = 1.32')")
    ax.legend(loc="lower right", fontsize=7.5, facecolor="#0F172A", edgecolor="#334155", labelcolor="#E2E8F0")
    ax.text(
        0.55,
        0.22,
        "Closest July 2020 sat:\nARIRANG-5 at 13.81 deg\n(drift -858.7 Hz/s)\n0 satellites inside 1 deg!\nERA5 22:00 UTC: Rain 2.0 mm/h",
        transform=ax.transAxes,
        color="#FDE68A",
        fontsize=7.8,
        bbox={"facecolor": "#1E1B4B", "edgecolor": "#6366F1", "boxstyle": "round,pad=0.4"},
    )
    _style(ax, "D. Closest July 2020 SGP4 Satellites vs OFF-1 Beam", "Minimum Angular Separation from OFF-1 (deg)", "Historical July 2020 Satellites (Wayback TLE)")

    fig.suptitle(
        "PROJECT AXIOM GEOLOCATOR (EXP-051) — Forensic Resolution of AX-RF-OFF1-BURST (GBT 2020-07-16)",
        color="#F8FAFC",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.955])
    fig.savefig(out_png, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_png


def _write_sky_map_html(summary: dict[str, Any], out_html: Path) -> None:
    """Generate self-contained interactive tangential Sky Map centered on verified OFF-1."""
    coords = summary["coordinates_verified"]
    off1 = coords["scans"]["OFF1_0012"]
    payload = {
        "center": {"ra": off1["ra_deg"], "dec": off1["dec_deg"], "fwhm_deg": off1["gbt_fwhm_arcmin"] / 60.0},
        "scans": [
            {
                "label": k,
                "ra": v["ra_deg"],
                "dec": v["dec_deg"],
                "utc": v["utc_start"],
                "role": v["role"],
                "offset": v["offset_from_on1_deg"],
            }
            for k, v in coords["scans"].items()
            if v["role"] in ("ON", "OFF")
        ],
        "objects": summary["astronomical_objects"]["objects"][:80],
        "satellites": summary["historical_satellites_july2020"]["candidates"][:25],
    }
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>AXIOM GEOLOCATOR — Mapa Celeste Interactivo (OFF-1)</title>
<style>
body{{margin:0;background:#050814;color:#e2e8f0;font-family:'Segoe UI',system-ui,sans-serif;overflow:hidden}}
#hud{{position:fixed;top:12px;left:12px;background:rgba(15,23,42,.92);border:1px solid #334155;border-radius:10px;padding:12px 16px;max-width:390px;z-index:10;font-size:12.5px}}
#hud h1{{margin:0 0 6px;font-size:15px;color:#38bdf8}}
#controls{{margin-top:8px;display:flex;flex-wrap:wrap;gap:6px}}
button{{background:#1e293b;color:#e2e8f0;border:1px solid #475569;border-radius:6px;padding:4px 9px;cursor:pointer;font-size:11.5px}}
button:hover{{background:#334155}}
#tip{{position:fixed;pointer-events:none;background:rgba(2,6,23,.95);border:1px solid #38bdf8;border-radius:7px;padding:7px 10px;font-size:12px;display:none;z-index:20}}
.legend{{margin-top:8px;font-size:11px;color:#94a3b8;line-height:1.5}}
canvas{{display:block;width:100vw;height:100vh;cursor:grab}}
</style></head><body>
<div id="hud">
  <h1>MAPA CELESTE — AX-RF-OFF1-BURST (GBT 2020-07-16)</h1>
  <div><b>Apuntamiento verificado OFF-1:</b> RA 17h 12m 40.48s (258.1687°), DEC +13° 24′ 13.62″ (+13.4038°) — <b>+1.000° N de Voyager 1</b></div>
  <div style="margin-top:4px;color:#fbbf24">Haz principal GBT (8.42 GHz): FWHM = 1.32′ (0.022°). Observación monoinstrumental: dirección verificada, distancia no triangulable geométricamente.</div>
  <div id="controls">
    <button onclick="setZoom(280)">Vista ±2° (Cruz ABACAD)</button>
    <button onclick="setZoom(2400)">Zoom Haz OFF-1 (±15′)</button>
    <button onclick="setZoom(38)">Vista Amplia (±22° Satélites)</button>
  </div>
  <div class="legend">
    <span style="color:#f43f5e">● OFF-1 (+1° N)</span> · <span style="color:#38bdf8">● ON-1/2/3 Voyager 1</span> · <span style="color:#a855f7">● OFF-2/3</span><br/>
    <span style="color:#fde68a">★ Estrellas MAST TIC/Gaia</span> · <span style="color:#34d399">◆ Radiofuentes NVSS/GB6</span> · <span style="color:#fb923c">▲ Satélites Julio 2020 (SGP4)</span>
  </div>
</div>
<div id="tip"></div>
<canvas id="c"></canvas>
<script>
const DATA = {_json_safe(payload)};
const canvas = document.getElementById('c'), ctx = canvas.getContext('2d'), tip = document.getElementById('tip');
let W, H, scale = 260, panX = 0, panY = 0, drag = false, lx = 0, ly = 0;
function resize(){{ W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; draw(); }}
window.addEventListener('resize', resize);
function setZoom(s){{ scale = s; panX = 0; panY = 0; draw(); }}
function proj(ra, dec){{
  const cosD = Math.cos(DATA.center.dec * Math.PI / 180);
  const dx = -(ra - DATA.center.ra) * cosD; // East to the left (standard astronomy)
  const dy = -(dec - DATA.center.dec);
  return [W/2 + panX + dx * scale, H/2 + panY + dy * scale];
}}
let hitList = [];
function draw(){{
  ctx.fillStyle = '#050814'; ctx.fillRect(0,0,W,H);
  hitList = [];
  // Coordinate grid
  const step = scale > 1000 ? 0.1 : (scale > 120 ? 0.5 : 5.0);
  ctx.strokeStyle = '#1e293b'; ctx.lineWidth = 1; ctx.font = '11px monospace'; ctx.fillStyle = '#475569';
  for(let d = -25; d <= 25; d += step){{
    const [x1, y1] = proj(DATA.center.ra + d, DATA.center.dec - 25);
    const [x2, y2] = proj(DATA.center.ra + d, DATA.center.dec + 25);
    ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke();
    const [xa, ya] = proj(DATA.center.ra - 25, DATA.center.dec + d);
    const [xb, yb] = proj(DATA.center.ra + 25, DATA.center.dec + d);
    ctx.beginPath(); ctx.moveTo(xa,ya); ctx.lineTo(xb,yb); ctx.stroke();
  }}
  // Reference rings around OFF-1 (1.32 arcmin FWHM, 15 arcmin, 1 deg, 15 deg)
  const [cx, cy] = proj(DATA.center.ra, DATA.center.dec);
  [[0.022,'#f43f5e','FWHM 1.32′'],[0.25,'#475569','15′'],[1.0,'#38bdf8','1.0° (Offset Voyager 1)'],[15.0,'#fb923c','15°']].forEach(([deg,col,lbl])=>{{
    const r = deg * scale;
    if(r > 3 && r < Math.max(W,H)*1.5){{
      ctx.strokeStyle = col; ctx.setLineDash([5,5]); ctx.beginPath(); ctx.arc(cx,cy,r,0,Math.PI*2); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = col; ctx.fillText(lbl, cx + r + 4, cy - 4);
    }}
  }});
  // Astronomical objects
  DATA.objects.forEach(o => {{
    if(o.ra_deg == null) return;
    const [x,y] = proj(o.ra_deg, o.dec_deg);
    if(x < -20 || x > W+20 || y < -20 || y > H+20) return;
    const isRadio = o.object_type.includes('Radio') || o.object_type === 'Pulsar';
    const isExo = o.object_type === 'ConfirmedExoplanet';
    ctx.fillStyle = isRadio ? '#34d399' : (isExo ? '#c084fc' : '#fde68a');
    ctx.beginPath(); ctx.arc(x,y, isRadio ? 4.5 : 3.2, 0, Math.PI*2); ctx.fill();
    hitList.push({{x,y,r:7, html:`<b>${{o.object_id}}</b> (${{o.catalog}})<br/>Tipo: ${{o.object_type}}<br/>RA=${{o.ra_deg}}°, DEC=${{o.dec_deg}}°<br/>Sep. OFF-1: ${{o.sep_arcmin}}′<br/>${{o.metric_value}}`}});
  }});
  // Satellites (July 2020 SGP4)
  DATA.satellites.forEach(s => {{
    const [x,y] = proj(s.ra_deg, s.dec_deg);
    if(x < -20 || x > W+20 || y < -20 || y > H+20) return;
    ctx.fillStyle = s.orbit_regime === 'LEO' ? '#fb923c' : '#818cf8';
    ctx.beginPath(); ctx.moveTo(x,y-6); ctx.lineTo(x+5,y+4); ctx.lineTo(x-5,y+4); ctx.closePath(); ctx.fill();
    if(scale < 80){{ ctx.font='10px monospace'; ctx.fillText(s.name.slice(0,14), x+7, y+3); }}
    hitList.push({{x,y,r:8, html:`<b>${{s.name}}</b> (NORAD ${{s.norad_id}}, ${{s.orbit_regime}})<br/>Época TLE: ${{s.tle_epoch_utc.slice(0,10)}}<br/>Sep. OFF-1: <b>${{s.min_sep_from_off1_deg}}°</b><br/>Deriva Doppler: <b>${{s.doppler_drift_hz_s}} Hz/s</b><br/>Dist: ${{s.range_km}} km`}});
  }});
  // 6 GBT ABACAD scans
  DATA.scans.forEach(sc => {{
    const [x,y] = proj(sc.ra, sc.dec);
    const col = sc.label === 'OFF1_0012' ? '#f43f5e' : (sc.role === 'ON' ? '#38bdf8' : '#a855f7');
    ctx.strokeStyle = col; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.arc(x,y,8,0,Math.PI*2); ctx.stroke();
    ctx.fillStyle = col; ctx.font = 'bold 12px monospace';
    ctx.fillText(sc.label, x + 11, y + 4);
    hitList.push({{x,y,r:10, html:`<b>GBT ${{sc.label}}</b> (${{sc.role}})<br/>RA=${{sc.ra}}°, DEC=${{sc.dec}}°<br/>UTC inicio: ${{sc.utc}}<br/>Offset vs ON-1: ${{sc.offset}}°`}});
  }});
}}
canvas.addEventListener('wheel', e=>{{ e.preventDefault(); scale *= e.deltaY < 0 ? 1.25 : 0.8; draw(); }});
canvas.addEventListener('mousedown', e=>{{ drag=true; lx=e.clientX; ly=e.clientY; }});
window.addEventListener('mouseup', ()=>{{ drag=false; }});
canvas.addEventListener('mousemove', e=>{{
  if(drag){{ panX += e.clientX - lx; panY += e.clientY - ly; lx=e.clientX; ly=e.clientY; draw(); return; }}
  const found = hitList.find(h => Math.hypot(h.x - e.clientX, h.y - e.clientY) <= h.r);
  if(found){{ tip.style.display='block'; tip.style.left=(e.clientX+14)+'px'; tip.style.top=(e.clientY+14)+'px'; tip.innerHTML=found.html; }}
  else tip.style.display='none';
}});
resize();
</script></body></html>"""
    out_html.write_text(html, encoding="utf-8")


def _write_earth_map_html(summary: dict[str, Any], out_html: Path) -> None:
    """Generate self-contained interactive Earth Geographic Map (GBT, NRQZ, Az 93.45 deg, tropospheric ray, subsat points)."""
    site = summary["coordinates_verified"]["detector_site"]
    off1 = summary["coordinates_verified"]["scans"]["OFF1_0012"]
    sats = summary["historical_satellites_july2020"]["candidates"][:20]
    payload = {"site": site, "off1": off1, "sats": sats, "weather": summary["historical_weather_era5"]["at_22_00_utc"]}
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>AXIOM GEOLOCATOR — Mapa Terrestre (Green Bank Telescope &amp; NRQZ)</title>
<style>
body{{margin:0;background:#060c1a;color:#e2e8f0;font-family:'Segoe UI',system-ui,sans-serif;overflow:hidden}}
#hud{{position:fixed;top:12px;left:12px;background:rgba(15,23,42,.93);border:1px solid #334155;border-radius:10px;padding:12px 16px;max-width:420px;z-index:10;font-size:12.5px}}
#hud h1{{margin:0 0 6px;font-size:15px;color:#34d399}}
#tip{{position:fixed;pointer-events:none;background:rgba(2,6,23,.95);border:1px solid #34d399;border-radius:7px;padding:7px 10px;font-size:12px;display:none;z-index:20}}
canvas{{display:block;width:100vw;height:100vh}}
</style></head><body>
<div id="hud">
  <h1>MAPA TERRESTRE — DETECTOR GBT, NRQZ Y HUELLA TROPOSFÉRICA</h1>
  <div><b>Detector:</b> Green Bank Telescope (38.4331° N, 79.8398° O, 807.43 m)</div>
  <div><b>Vector OFF-1 (22:23 UTC):</b> Az = {off1['az_mid_deg']}° (Este), El = {off1['el_mid_deg']}° (Masa de aire = {off1['airmass_mid']})</div>
  <div><b>Intersección troposférica (2–10 km alt.):</b> 4.1 – 20.4 km al Este de GBT (condado de Pocahontas/Highland VA). Lluvia ERA5: <b>2.0 mm/h, 96% nubes</b>.</div>
  <div style="margin-top:5px;color:#fbbf24"><b>Aviso científico:</b> Observación monoinstrumental — se grafica la ubicación del detector, la proyección atmosférica del haz y puntos sub-satelitales históricos (julio 2020), sin triangulación geométrica del emisor.</div>
</div>
<div id="tip"></div>
<canvas id="c"></canvas>
<script>
const D = {_json_safe(payload)};
const canvas = document.getElementById('c'), ctx = canvas.getContext('2d'), tip = document.getElementById('tip');
let W, H, hitList = [];
function resize(){{ W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; draw(); }}
window.addEventListener('resize', resize);
function ll2xy(lat, lon){{
  // Focus on Western Hemisphere / Atlantic (-135 to +15 lon, -15 to +65 lat)
  const x = ((lon - (-135)) / 150) * W;
  const y = ((65 - lat) / 80) * H;
  return [x, y];
}}
function draw(){{
  ctx.fillStyle = '#060c1a'; ctx.fillRect(0,0,W,H);
  hitList = [];
  // Graticule
  ctx.strokeStyle = '#1e293b'; ctx.lineWidth = 1; ctx.font = '11px monospace'; ctx.fillStyle = '#475569';
  for(let lon = -130; lon <= 10; lon += 10){{
    const [x] = ll2xy(0, lon); ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,H); ctx.stroke();
    ctx.fillText(lon+'°', x+3, H-8);
  }}
  for(let lat = -10; lat <= 60; lat += 10){{
    const [,y] = ll2xy(lat, -135); ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke();
    ctx.fillText(lat+'°', 6, y-3);
  }}
  // Equator highlight (GEO belt ground track)
  const [,eqY] = ll2xy(0, -135);
  ctx.strokeStyle = '#6366f1'; ctx.setLineDash([6,4]); ctx.beginPath(); ctx.moveTo(0,eqY); ctx.lineTo(W,eqY); ctx.stroke(); ctx.setLineDash([]);
  ctx.fillStyle = '#818cf8'; ctx.fillText('Ecuador / Cinturón Sub-Satelital GEO (0° Lat)', 14, eqY - 6);
  // Simplified US East Coast & Atlantic reference box
  const [gx, gy] = ll2xy(D.site.lat_deg, D.site.lon_deg);
  // NRQZ ~13,000 sq mi zone
  ctx.strokeStyle = '#10b981'; ctx.fillStyle = 'rgba(16,185,129,0.14)'; ctx.lineWidth = 1.6;
  ctx.beginPath(); ctx.arc(gx, gy, 28, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#6ee7b7'; ctx.fillText('NRQZ (Zona de Silencio Radio)', gx - 85, gy - 34);
  // Pointing Azimuth vector (93.45 deg -> nearly due East)
  const azRad = D.off1.az_mid_deg * Math.PI / 180;
  const vx = Math.sin(azRad), vy = -Math.cos(azRad);
  ctx.strokeStyle = '#f43f5e'; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.moveTo(gx, gy); ctx.lineTo(gx + vx*240, gy + vy*240); ctx.stroke();
  ctx.fillStyle = '#fda4af'; ctx.font = 'bold 12px monospace';
  ctx.fillText('Az 93.45° · El 26.13° (Haz OFF-1 hacia el Este)', gx + vx*110, gy + vy*110 - 8);
  // GBT marker
  ctx.fillStyle = '#38bdf8'; ctx.beginPath(); ctx.arc(gx, gy, 7, 0, Math.PI*2); ctx.fill();
  hitList.push({{x:gx,y:gy,r:12,html:`<b>Green Bank Telescope (100 m)</b><br/>38.4331° N, 79.8398° O · 807.43 m<br/>Clima 2020-07-16 22:00 UTC: Lluvia 2.0 mm/h, 96% nubes`}});
  // Sub-satellite points for July 2020 historical satellites
  D.sats.forEach(s => {{
    const [sx, sy] = ll2xy(s.subsat_lat_deg, s.subsat_lon_deg);
    ctx.fillStyle = s.orbit_regime === 'LEO' ? '#fb923c' : '#a5b4fc';
    ctx.beginPath(); ctx.arc(sx, sy, s.orbit_regime === 'LEO' ? 6 : 4.5, 0, Math.PI*2); ctx.fill();
    if(s.orbit_regime === 'LEO' || s.min_sep_from_off1_deg < 19.5){{
      ctx.font = '10px monospace'; ctx.fillText(s.name.slice(0,15), sx+8, sy+3);
    }}
    hitList.push({{x:sx,y:sy,r:8,html:`<b>${{s.name}}</b> (${{s.orbit_regime}}, NORAD ${{s.norad_id}})<br/>Sub-sat: ${{s.subsat_lat_deg}}°, ${{s.subsat_lon_deg}}° · Alt: ${{s.alt_km}} km<br/>Sep. angular desde GBT: <b>${{s.min_sep_from_off1_deg}}°</b><br/>Deriva Doppler: ${{s.doppler_drift_hz_s}} Hz/s`}});
  }});
}}
canvas.addEventListener('mousemove', e=>{{
  const f = hitList.find(h => Math.hypot(h.x-e.clientX, h.y-e.clientY) <= h.r);
  if(f){{ tip.style.display='block'; tip.style.left=(e.clientX+14)+'px'; tip.style.top=(e.clientY+14)+'px'; tip.innerHTML=f.html; }}
  else tip.style.display='none';
}});
resize();
</script></body></html>"""
    out_html.write_text(html, encoding="utf-8")


def _write_orbital_3d_html(summary: dict[str, Any], out_html: Path) -> None:
    """Generate interactive 3D Orbital Reconstruction (drag to rotate, scroll to zoom, time slider 22:19–22:25 UTC)."""
    trajs = summary["historical_satellites_july2020"]["trajectories_3d_top12"]
    off1 = summary["coordinates_verified"]["scans"]["OFF1_0012"]
    # Compute GBT ECI position at 2020-07-16 22:23:22 UTC via Skyfield
    from skyfield.api import load, wgs84

    ts = load.timescale()
    t_pk = ts.utc(2020, 7, 16, 22, 23, 22)
    gbt_eci = wgs84.latlon(38.4331, -79.8398, elevation_m=807.43).at(t_pk).position.km.tolist()
    # Unit direction vector in ECI for OFF-1 (RA=258.1687, DEC=+13.4038)
    import math

    ra_r, dec_r = math.radians(off1["ra_deg"]), math.radians(off1["dec_deg"])
    beam_dir = [math.cos(dec_r) * math.cos(ra_r), math.cos(dec_r) * math.sin(ra_r), math.sin(dec_r)]
    payload = {"gbt_eci": [round(x, 1) for x in gbt_eci], "beam_dir": beam_dir, "trajs": trajs}
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>AXIOM GEOLOCATOR — Reconstrucción Orbital 3D (2020-07-16)</title>
<style>
body{{margin:0;background:#030712;color:#e2e8f0;font-family:'Segoe UI',system-ui,sans-serif;overflow:hidden}}
#hud{{position:fixed;top:12px;left:12px;background:rgba(15,23,42,.92);border:1px solid #334155;border-radius:10px;padding:12px 16px;max-width:410px;z-index:10;font-size:12.5px}}
#hud h1{{margin:0 0 6px;font-size:15px;color:#818cf8}}
input[type=range]{{width:100%;margin-top:6px}}
canvas{{display:block;width:100vw;height:100vh;cursor:grab}}
</style></head><body>
<div id="hud">
  <h1>RECONSTRUCCIÓN ORBITAL 3D — 16 JUL 2020 22:19–22:25 UTC</h1>
  <div>Arrastra para rotar 3D · Rueda para zoom. Escala ECI real (Tierra R=6,371 km, GEO R=42,164 km).</div>
  <div style="margin-top:6px">Instante: <b id="tlabel">22:23:00 UTC</b></div>
  <input id="tslider" type="range" min="0" max="12" step="1" value="8"/>
  <div style="margin-top:6px;font-size:11px;color:#94a3b8">
    <span style="color:#38bdf8">● GBT (West Virginia)</span> · <span style="color:#f43f5e">━ Haz OFF-1 (RA 258.17°, DEC +13.40°)</span><br/>
    <span style="color:#fb923c">● LEO (ARIRANG-5, SMAP · ≥13.8° fuera)</span> · <span style="color:#a5b4fc">● GEO (NSS-7, SKYNET 5C, WGS F3 · ≥18.6° fuera)</span>
  </div>
</div>
<canvas id="c"></canvas>
<script>
const D = {_json_safe(payload)};
const canvas = document.getElementById('c'), ctx = canvas.getContext('2d');
const slider = document.getElementById('tslider'), tlabel = document.getElementById('tlabel');
let W, H, yaw = 0.9, pitch = 0.35, zoom = 0.0085, drag = false, lx = 0, ly = 0;
function resize(){{ W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; draw(); }}
window.addEventListener('resize', resize);
function proj3(x,y,z){{
  const cy = Math.cos(yaw), sy = Math.sin(yaw);
  const cp = Math.cos(pitch), sp = Math.sin(pitch);
  const x1 = x*cy - y*sy, y1 = x*sy + y*cy;
  const y2 = y1*cp - z*sp, z2 = y1*sp + z*cp;
  const persp = 90000 / (90000 - y2);
  return [W/2 + x1 * zoom * persp, H/2 - z2 * zoom * persp, y2];
}}
function draw(){{
  const ti = parseInt(slider.value);
  const min = 19 + Math.floor(ti*30/60), sec = (ti*30)%60;
  tlabel.textContent = `2020-07-16 22:${{String(min).padStart(2,'0')}}:${{String(sec).padStart(2,'0')}} UTC`;
  ctx.fillStyle = '#030712'; ctx.fillRect(0,0,W,H);
  // Earth wireframe sphere R = 6371 km
  const R = 6371;
  ctx.strokeStyle = 'rgba(56,189,248,0.22)'; ctx.lineWidth = 1;
  for(let lat=-60; lat<=60; lat+=30){{
    ctx.beginPath();
    for(let lon=0; lon<=360; lon+=12){{
      const lr=lat*Math.PI/180, ar=lon*Math.PI/180;
      const [px,py] = proj3(R*Math.cos(lr)*Math.cos(ar), R*Math.cos(lr)*Math.sin(ar), R*Math.sin(lr));
      if(lon===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
    }}
    ctx.stroke();
  }}
  for(let lon=0; lon<360; lon+=30){{
    ctx.beginPath();
    for(let lat=-90; lat<=90; lat+=10){{
      const lr=lat*Math.PI/180, ar=lon*Math.PI/180;
      const [px,py] = proj3(R*Math.cos(lr)*Math.cos(ar), R*Math.cos(lr)*Math.sin(ar), R*Math.sin(lr));
      if(lat===-90) ctx.moveTo(px,py); else ctx.lineTo(px,py);
    }}
    ctx.stroke();
  }}
  // GBT site + OFF-1 pointing ray (48,000 km long to compare with GEO shell)
  const g = D.gbt_eci, b = D.beam_dir;
  const [gx, gy] = proj3(g[0], g[1], g[2]);
  const [bx, by] = proj3(g[0]+b[0]*48000, g[1]+b[1]*48000, g[2]+b[2]*48000);
  ctx.strokeStyle = '#f43f5e'; ctx.lineWidth = 2.6;
  ctx.beginPath(); ctx.moveTo(gx,gy); ctx.lineTo(bx,by); ctx.stroke();
  ctx.fillStyle = '#38bdf8'; ctx.beginPath(); ctx.arc(gx,gy,6,0,Math.PI*2); ctx.fill();
  ctx.fillStyle = '#bae6fd'; ctx.font = 'bold 12px monospace'; ctx.fillText('GBT', gx+8, gy-4);
  ctx.fillStyle = '#fda4af'; ctx.fillText('Haz OFF-1 (RA 258.17°, DEC +13.40°)', bx+6, by);
  // Satellite 3D ECI trajectories
  D.trajs.forEach(tr => {{
    const col = tr.regime === 'LEO' ? '#fb923c' : '#a5b4fc';
    ctx.strokeStyle = col; ctx.lineWidth = 1.4;
    ctx.beginPath();
    tr.eci_km.forEach((p, idx) => {{
      const [px, py] = proj3(p[0], p[1], p[2]);
      if(idx===0) ctx.moveTo(px,py); else ctx.lineTo(px,py);
    }});
    ctx.stroke();
    const cur = tr.eci_km[Math.min(ti, tr.eci_km.length-1)];
    const [sx, sy] = proj3(cur[0], cur[1], cur[2]);
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(sx,sy,4.5,0,Math.PI*2); ctx.fill();
    ctx.font = '10.5px monospace'; ctx.fillText(`${{tr.name.slice(0,14)}} (${{tr.min_sep_deg}}°)`, sx+7, sy+3);
  }});
}}
slider.addEventListener('input', draw);
canvas.addEventListener('wheel', e=>{{ e.preventDefault(); zoom *= e.deltaY < 0 ? 1.18 : 0.85; draw(); }});
canvas.addEventListener('mousedown', e=>{{ drag=true; lx=e.clientX; ly=e.clientY; }});
window.addEventListener('mouseup', ()=>{{ drag=false; }});
canvas.addEventListener('mousemove', e=>{{ if(drag){{ yaw += (e.clientX-lx)*0.008; pitch += (e.clientY-ly)*0.008; lx=e.clientX; ly=e.clientY; draw(); }} }});
resize();
</script></body></html>"""
    out_html.write_text(html, encoding="utf-8")


def _write_investigation_docx(summary: dict[str, Any], fig_png: Path, out_docx: Path) -> None:
    """Create publication-grade Spanish Word forensic report `INVESTIGACION_OFF1.docx`."""
    doc = Document()
    title = doc.add_heading("AXIOM GEOLOCATOR — Investigación Forense Espacio-Temporal", level=0)
    for run in title.runs:
        run.font.color.rgb = RGBColor(0x0B, 0x3D, 0x91)

    p = doc.add_paragraph()
    p.add_run("Candidato investigado: ").bold = True
    p.add_run("AX-RF-OFF1-BURST (EXP-026 / EXP-051) — Green Bank Telescope (16 de julio de 2020)\n")
    p.add_run("Autoría: ").bold = True
    p.add_run("JackStar Systems — PROJECT AXIOM v0.3.1 (EVENT HORIZON)\n")
    p.add_run("Fecha de generación: ").bold = True
    p.add_run(f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n")
    p.add_run("Veredicto científico final: ").bold = True
    p.add_run(
        "RESUELTO — Celda convectiva de lluvia troposférica cruzando el haz del GBT a El=25.9° (masa de aire 2.29) "
        "produciendo un aumento plano y no polarizado de +280% (3.80×) en T_sys a través de 187.5 MHz, "
        "combinado con un artefacto de falta de normalización de varianza por fila temporal en el detector de Fase II/III."
    )

    doc.add_heading("1. Resumen Ejecutivo y Cinco Pruebas Independientes", level=1)
    doc.add_paragraph(
        "Tras detectar una inconsistencia de coordenadas heredada de Fase II (donde los picos de OFF-1 reciclaban las "
        "coordenadas de ON-1 / Voyager 1), el módulo AXIOM GEOLOCATOR extrajo las cabeceras nativas HDF5 de los seis "
        "escaneos ABACAD y consultó directamente los archivos de voltaje crudo I/Q dual-polarización (BLP23 GUPPI RAW, "
        "17.18 GB por archivo) en los servidores de Berkeley mediante lecturas parciales HTTP 206 Range."
    )
    for bullet in [
        "Coordenadas reales verificadas de OFF-1 (0012): RA = 17h 12m 40.48s (258.1687°), DEC = +13° 24′ 13.62″ (+13.4038°), exactamente +1.000° al Norte de Voyager 1, con seguimiento estable TRK_MODE=TRACK (Az 92.72°→93.52°, El 25.24°→26.21°).",
        "Perfil continuo en 6 escaneos (31.4 min): la potencia de banda ancha subió de 1.00× (ON-1) a 3.80× en OFF-1 (pico exacto 22:23:22.034 UTC en datos de 1.074 s) y continuó decayendo suavemente incluso tras mover la antena 1.0° en ON-2 (2.34×→1.62×) y OFF-2 (1.64×→1.24×), volviendo a 0.98× en OFF-3.",
        "Polarimetría Stokes real en 187.5 MHz (BLP23 GUPPI RAW): subida espectralmente plana de +238% a +258% entre 8253 y 8438 MHz con razón instrumental P_R/P_L constante dentro de 1.3% (1.6295→1.6085, L/I ~ 0.06), demostrando emisión térmica no polarizada (calibrado contra Voyager 1 RCP V/I = +0.820 en 8419.54 MHz).",
        "Meteorología histórica real ERA5 (Green Bank, WV, 2020-07-16 22:00 UTC): lluvia activa de 2.0 mm/h (tras 5.3 mm/h a las 20:00 UTC), 96% de nubosidad, 87% HR (WMO 61), consistente físicamente con +50–70 K de emisión atmosférica en banda X a masa de aire 2.29 sobre un receptor criogénico de ~25 K.",
        "Prueba decisiva de normalización temporal: al dividir cada bin temporal de OFF-1 por su mediana de banda ancha antes de buscar líneas estrechas en 943,718 canales finos, los 79 picos desaparecen completamente (0 canales ≥ 6σ, máx 4.94σ), mientras el calibrador Voyager 1 en ON-1 permanece intacto (SNR 66.15 a deriva cero y 558σ con de-drifting).",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    if fig_png.exists():
        doc.add_heading("2. Evidencia Gráfica Medida (EXP-051)", level=1)
        doc.add_picture(str(fig_png), width=Inches(6.3))

    doc.add_heading("3. Cabeceras Verificadas de los Seis Escaneos ABACAD", level=1)
    tbl = doc.add_table(rows=1, cols=7)
    tbl.style = "Table Grid"
    for i, h in enumerate(["Escaneo", "RA (J2000)", "DEC (J2000)", "Offset vs ON-1", "UTC Inicio", "Az / El (deg)", "Deriva Sideral"]):
        tbl.rows[0].cells[i].text = h
    for sc in ("ON1_0011", "OFF1_0012", "ON2_0013", "OFF2_0014", "ON3_0015", "OFF3_0016"):
        v = summary["coordinates_verified"]["scans"][sc]
        row = tbl.add_row().cells
        row[0].text = sc
        row[1].text = f"{v['ra_hms']} ({v['ra_deg']}°)"
        row[2].text = f"{v['dec_dms']} ({v['dec_deg']}°)"
        row[3].text = f"{v['offset_from_on1_deg']:.3f}°"
        row[4].text = v["utc_start"][11:19]
        row[5].text = f"{v['az_mid_deg']:.2f}° / {v['el_mid_deg']:.2f}°"
        row[6].text = f"{v['expected_sidereal_doppler_drift_hz_s']:+.3f} Hz/s"

    doc.add_heading("4. Catálogos Astronómicos, Efemérides JPL Horizons y Satélites Julio 2020 (SGP4)", level=1)
    sats = summary["historical_satellites_july2020"]
    astro = summary["astronomical_objects"]
    doc.add_paragraph(
        f"Se propagaron {sats['total_historical_tles_loaded']} satélites únicos desde snapshots históricos reales de "
        f"julio 2020 (Internet Archive Wayback Machine / CelesTrak 2020-07-04 y 2020-07-15, cero TLEs modernos extrapolados): "
        f"{sats['above_horizon_at_gbt']} estuvieron sobre el horizonte de GBT y 0 atravesaron un cono de 1° alrededor de OFF-1 "
        f"(más cercanos: ARIRANG-5 LEO a 13.81° con deriva -858.7 Hz/s; SMAP a 14.53° con -1522.8 Hz/s; cinturón GEO NSS-7 / "
        f"SKYNET 5C / WGS F3 a 18.6°–20.3°). En catálogos celestes se verificaron {astro['total_objects']} objetos reales "
        "(30 estrellas NASA MAST TICv8/Gaia, 20 radiofuentes NVSS, 3 GB6, 1 púlsar ATNF, 9 exoplanetas NASA y 17 cuerpos/sondas JPL Horizons)."
    )

    doc.add_heading("5. Evaluación Comparada de Hipótesis", level=1)
    htbl = doc.add_table(rows=1, cols=4)
    htbl.style = "Table Grid"
    for i, h in enumerate(["#", "Hipótesis", "Veredicto", "Sustento Principal"]):
        htbl.rows[0].cells[i].text = h
    for hyp in summary["hypotheses_ranked"]:
        r = htbl.add_row().cells
        r[0].text = str(hyp["rank"])
        r[1].text = hyp["hypothesis"]
        r[2].text = hyp["verdict"]
        r[3].text = hyp["evidence_for"][:240]

    doc.add_heading("6. Reproducción Virtual en AstroControlSim y Limitaciones Epistémicas", level=1)
    rep = summary["astrocontrol_virtual_replay"]["payload"]
    doc.add_paragraph(
        f"Se reprodujo el apuntamiento histórico verificado (Az={rep['commanded_az_deg']}°, El={rep['commanded_el_deg']}°) "
        f"sobre el arreglo virtual de {rep['antennas_confirmed']} antenas mediante trama TCP de 86 bytes (etiquetado estrictamente "
        "como SIMULATED_INSTRUMENT, nunca como nueva observación física). Se distingue explícitamente entre la ubicación del detector "
        "(GBT), la dirección de apuntamiento (+1° N de Voyager 1) y la ubicación del emisor, sin inventar triangulación monoinstrumental."
    )
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))


def export_geolocator_desktop_package(summary: dict[str, Any], desktop_base: Path | None = None) -> dict[str, str]:
    """Export all 9 required deliverables into `Desktop/AXIOM/12_GEOLOCALIZACION/` and mirror key assets to repo."""
    root = find_repo_root()
    desk_dir = (desktop_base or (Path.home() / "Desktop" / "AXIOM")) / "12_GEOLOCALIZACION"
    desk_dir.mkdir(parents=True, exist_ok=True)
    repo_geo = root / "results" / "geolocator"
    repo_geo.mkdir(parents=True, exist_ok=True)

    # 1. Publication figure
    fig_png = root / "results" / "figures" / "exp_051_geolocator_off1_forensics.png"
    generate_forensics_figure(summary, fig_png)
    shutil.copy2(fig_png, desk_dir / "exp_051_geolocator_off1_forensics.png")

    # 2. COORDENADAS_VERIFICADAS.json
    coords_path = desk_dir / "COORDENADAS_VERIFICADAS.json"
    coords_json = _json_safe(summary["coordinates_verified"], indent=2, ensure_ascii=False)
    coords_path.write_text(coords_json, encoding="utf-8")
    (repo_geo / "COORDENADAS_VERIFICADAS.json").write_text(coords_json, encoding="utf-8")

    # 3. SATELITES_CANDIDATOS.csv
    sats = summary["historical_satellites_july2020"]["candidates"]
    sat_csv = desk_dir / "SATELITES_CANDIDATOS.csv"
    if sats:
        fields = list(sats[0].keys())
        for dest in (sat_csv, repo_geo / "SATELITES_CANDIDATOS.csv"):
            with dest.open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=fields)
                w.writeheader()
                w.writerows(sats)

    # 4. OBJETOS_ASTRONOMICOS.csv
    objs = summary["astronomical_objects"]["objects"]
    obj_csv = desk_dir / "OBJETOS_ASTRONOMICOS.csv"
    if objs:
        fields = sorted({k for o in objs for k in o.keys()})
        for dest in (obj_csv, repo_geo / "OBJETOS_ASTRONOMICOS.csv"):
            with dest.open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=fields)
                w.writeheader()
                w.writerows(objs)

    # 5. CRONOLOGIA_UTC.md
    scans = summary["coordinates_verified"]["scans"]
    pk = summary["continuum_and_forensics"]["hires_off1_peak"]
    w22 = summary["historical_weather_era5"]["at_22_00_utc"]
    crono_md = f"""# Cronología UTC Verificada — AX-RF-OFF1-BURST (16 de julio de 2020)

> **Fuente:** Cabeceras nativas HDF5 de los 6 escaneos ABACAD + GUPPI RAW (`BLP23`) vía HTTP 206 Range + ERA5 Green Bank WV.

| Hora UTC Exacta | Evento Verificado | Apuntamiento / Potencia Relativa (vs ON-1) |
| :--- | :--- | :--- |
| `2020-07-16 20:00:00` | Tormenta convectiva en Green Bank WV (ERA5) | Lluvia `5.3 mm/h`, nubosidad `94%`, `WMO 63` |
| `2020-07-16 22:00:00` | Lluvia activa al inicio de la campaña GBT (ERA5) | Lluvia `2.0 mm/h`, nubosidad `96%`, HR `87%`, `WMO 61` |
| `2020-07-16 22:13:56.000` | Inicio **`ON-1` (`0011`, Voyager 1)** | `RA 258.1687°, DEC +12.4038°` · Potencia basal `1.00×` |
| `2020-07-16 22:19:14.000` | Inicio **`OFF-1` (`0012`, +1.000° Norte)** | `RA 258.1687°, DEC +13.4038°`, `Az 92.72°, El 25.24°`, `TRK_MODE=TRACK` (`1.10×`) |
| `2020-07-16 22:21:21.775` | Inicio ascenso suave de $T_{{sys}}$ (`bin 7`) | Potencia sube `+12%` → `+44%` (`bin 8`) → `+138%` (`bin 9`) |
| `2020-07-16 22:22:34.790` | Inicio concentración de los 79 picos (`bin 11`) | Potencia continua `3.57×` (`10` picos en detector no normalizado) |
| `2020-07-16 22:22:53.043` | Meseta máxima (`bin 12`) | Potencia continua `3.68×` (`28` picos) |
| **`{pk.get('peak_utc', '2020-07-16 22:23:22.034')}`** | **Pico absoluto en resolución `1.074 s` (`HIRES_OFF1`)** | **`3.80×` vs ON-1 (`+{pk.get('peak_increase_pct', 250.55)}%` vs inicio OFF-1), `bin 13` (`33` picos)** |
| `2020-07-16 22:24:06.058` | Fin de `OFF-1` (`0012`) | Potencia todavía elevada en `2.81×` |
| `2020-07-16 22:24:32.000` | Inicio **`ON-2` (`0013`, vuelta 1° S a Voyager 1)** | **La potencia continúa bajando suavemente `2.34× → 1.62×`** pese al cambio de apuntamiento |
| `2020-07-16 22:29:49.000` | Inicio **`OFF-2` (`0014`, +1° Este en RA)** | Decaimiento residual `1.64× → 1.24×` (explica además el shift `OFF-2→OFF-3` de `EXP-050`) |
| `2020-07-16 22:35:10.000` | Inicio **`ON-3` (`0015`, Voyager 1)** | Casi despejado (`1.16× → 1.08×`) |
| `2020-07-16 22:40:28.000` | Inicio **`OFF-3` (`0016`, -1° Sur en DEC)** | Línea base completamente restaurada (`1.04× → 0.94×`, mediana `0.983×`) |
"""
    (desk_dir / "CRONOLOGIA_UTC.md").write_text(crono_md, encoding="utf-8")

    # 6. HIPOTESIS_DE_ORIGEN.md
    hyp_lines = [
        "# Evaluación Forense de Hipótesis de Origen — AX-RF-OFF1-BURST\n",
        "> **Distinción epistémica obligatoria:** Se separa estrictamente la ubicación del detector (`GBT, 38.4331° N, 79.8398° O`), "
        "la dirección de apuntamiento (`OFF-1: RA 258.1687°, DEC +13.4038°`) y la ubicación real del fenómeno físico. "
        "Con un solo radiotelescopio no existe triangulación geométrica.\n",
    ]
    for h in summary["hypotheses_ranked"]:
        hyp_lines.append(f"## {h['rank']}. {h['hypothesis']}\n")
        hyp_lines.append(f"- **Veredicto:** `{h['verdict']}` (Confianza: **{h['confidence']}**)")
        hyp_lines.append(f"- **Evidencia a favor:** {h['evidence_for']}")
        hyp_lines.append(f"- **Evidencia en contra / límites:** {h['evidence_against']}\n")
    (desk_dir / "HIPOTESIS_DE_ORIGEN.md").write_text("\n".join(hyp_lines), encoding="utf-8")

    # 7, 8, 9: Interactive HTML maps + Word DOCX
    sky_html = desk_dir / "MAPA_CELESTE.html"
    earth_html = desk_dir / "MAPA_TERRESTRE.html"
    orb_html = desk_dir / "RECONSTRUCCION_ORBITAL_3D.html"
    docx_path = desk_dir / "INVESTIGACION_OFF1.docx"

    _write_sky_map_html(summary, sky_html)
    _write_earth_map_html(summary, earth_html)
    _write_orbital_3d_html(summary, orb_html)
    _write_investigation_docx(summary, fig_png, docx_path)

    # Mirror interactive HTMLs inside repo results/geolocator for Observatory UI access
    shutil.copy2(sky_html, repo_geo / "MAPA_CELESTE.html")
    shutil.copy2(earth_html, repo_geo / "MAPA_TERRESTRE.html")
    shutil.copy2(orb_html, repo_geo / "RECONSTRUCCION_ORBITAL_3D.html")

    return {
        "desktop_folder": str(desk_dir),
        "docx": str(docx_path),
        "sky_map": str(sky_html),
        "earth_map": str(earth_html),
        "orbital_3d": str(orb_html),
        "coords_json": str(coords_path),
        "satellites_csv": str(sat_csv),
        "objects_csv": str(obj_csv),
        "figure_png": str(fig_png),
    }
