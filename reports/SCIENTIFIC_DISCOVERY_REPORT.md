# PROJECT AXIOM — FASE II: Informe de Descubrimiento Científico y Auditoría Empírica

**Ecosistema:** *JackStar Observatory — Powered by AXIOM*  
**Fecha de campaña:** 2026-12-07 UTC  
**Criterio epistemológico:** *Datos reales como fundamento. Matemáticas como lenguaje. Simulación como laboratorio. Inteligencia artificial como herramienta de descubrimiento. Evidencia reproducible como criterio de verdad.*

---

## 1. Resumen Ejecutivo para el Investigador (Lenguaje Accesible)

En esta Fase II no nos limitamos a construir código: auditamos de forma implacable nuestros propios resultados de la Fase I, corregimos **cinco fallos reales de integridad científica** detectados en `omnisky-miner` y `AstroControlSim`, integramos los tres proyectos bajo un contrato de eventos versionado, descargamos **nuevas observaciones astronómicas y geofísicas públicas reales**, y ejecutamos la campaña completa **`EXP-006` a `EXP-024`**.

### ¿Qué descubrimos realmente — sin inflar métricas ni inventar hallazgos?

1. **Búsqueda ciega completa en radioastronomía real (Green Bank Telescope, cadencia ABAC de 4 barridos):**
   - Analizamos **3.774.880 canales finos de radiofrecuencia** (`202,55 MB`, `19,5 minutos` reales de observación en banda X `8418,5–8421,4 MHz`, `57,57 millones` de ensayos frecuencia-deriva por barrido) más dos barridos de alta resolución temporal (`1,07 s`).
   - **Señal espacial real confirmada (`AX-RF-000001`):** El sistema recuperó de forma totalmente ciega la portadora en banda X de la sonda **Voyager 1** a `8419,542731 MHz` (`SNR = 558,3`, deriva `-0,350 Hz/s`) con patrón espacial exacto **ABAC = `1010`** (presente en `ON-1` y `ON-2`, ausente en `OFF-1` y `OFF-2`) y midió un corrimiento real entre `ON-1` y `ON-2` (`636 s` después) de **`-237,49 Hz`** (`-0,3734 Hz/s`), consistente con la rotación terrestre respecto a Voyager 1.
   - **Hallazgo observacional curioso (`OFF-1`):** El barrido de cielo de referencia `OFF-1` (`0012`) mostró súbitamente **48 picos estrechos estacionarios (`deriva = 0,000 Hz/s`, `SNR 11,0–12,0`)**, mientras que `OFF-2` (`0014`) mostró **cero**. `AXIOM Explain` descartó correctamente que se tratara de fuentes celestes y los clasificó como **artefactos instrumentales / birdies intermitentes del receptor** (`AX-RF-000002` a `AX-RF-000009`).
   - **Veredicto honesto:** Fuera de Voyager 1 y de los artefactos estacionarios de `OFF-1`, quedaron **0 anomalías extraterrestres o celestes sin resolver** por encima de `SNR >= 10` en esta banda de `2,93 MHz`.
2. **Auditoría honesta de los `ROC-AUC = 1,000` de la Fase I (resultados realistas tras endurecer las pruebas):**
   - **SETI cruzado entre barridos independientes (`EXP-022` / `EXP-024`):** Al entrenar estrictamente en `OFF-1`, validar en `OFF-2` y evaluar en `ON-2` con señales débiles realistas (`2,4` a `14,0 sigma` integrados), el `1,000` artificial bajó a curvas realistas de sensibilidad: baseline lineal `ROC-AUC = 0,647` (IC 95% `[0,570; 0,715]`), `AXIOM Cortex` no supervisado `0,714` (`[0,643; 0,798]`, `0,00` falsas alarmas/hora), y el clasificador calibrado auditado **`0,800`** (`[0,734; 0,864]`, Brier `0,179`), alcanzando `0,951–0,978` a `14 sigma`.
   - **Biofirmas agnósticas con falsos positivos abióticos duros (`EXP-013`):** Al introducir **60 planetas sin vida con fuerte desequilibrio abiótico** (fotólisis UV de $\text{CO}_2$ en enanas M generando $\text{O}_2+\text{CO}$ y desgasificación volcánica $\text{CO}+\text{CH}_4+\text{H}_2$), el detector ingenuo de Gibbs de la Fase I **se desplomó de `1,000` a `ROC-AUC = 0,556`** (`100%` de falsos positivos en mundos abióticos difíciles). Al incorporar el contexto fotoquímico $\text{CO}/(\text{CO}+\text{CH}_4)$ y flujo UV, la discriminación subió a **`ROC-AUC = 0,9986`** (IC 95% `[0,9945; 1,000]`, FPR abiótico duro `0,0%`).
3. **Red real de 3 observatorios de ondas gravitacionales (`EXP-009` — `GW170814`):**
   - Procesamos datos reales `H1` (Hanford), `L1` (Livingston) y `V1` (Virgo). Todos los retardos respetaron estrictamente el cono de luz: `H1–L1 = 8,06 ms` (`r = -0,301`, reproduciendo Abbott et al. 2017 `~8 ms`, límite `10,01 ms`), `H1–V1 = 23,93 ms` (límite `27,28 ms`) y `L1–V1 = -21,24 ms` (límite `26,45 ms`).
4. **Correlación solar real NOAA SWPC con control nulo riguroso (`EXP-023`):**
   - Sobre `123` registros reales de radio solar `F10.7` (`2800 MHz`, media `109,64 sfu`) y `56` ventanas alineadas de 3 horas de rayos X `GOES-18` vs índice geomagnético `Kp`, la correlación instantánea fue `r = 0,0371` con `p = 0,896` bajo `2.000` desplazamientos circulares: **resultado negativo honesto** (la respuesta geomagnética a eyecciones coronales tiene retardo físico de `1–3 días`, no instantáneo).
5. **Descubrimiento ciego de leyes dinámicas y canal bidireccional (`EXP-006`, `EXP-007`, `EXP-008`):**
   - `SINDy` reconstruyó de forma ciega la ecuación diferencial no lineal acoplada `d²x_a/dt² = -1,4434 x_a - 0,4281 x_b - 0,3468 x_a³` (valores reales `-1,44`, `-0,42`, `-0,35`, error de acoplamiento `0,0081`, $R^2 = 0,999988$ fuera de muestra, `0` términos espurios) y devolvió exactamente `0,0000` en el control nulo $\varepsilon = 0$.
   - El canal digital bidireccional (`EXP-007`) transmitió a `0,190 bits/sim-s` (`BER = 0,125`, coste `0,0198` unidades de energía/bit), cayendo a ruido puro (`BER = 0,625`, capacidad ~`0`) cuando $\varepsilon = 0$.
   - La búsqueda evolutiva (`EXP-008`) rechazó y archivó `3` configuraciones taquiónicas inestables ($\varepsilon \ge 1,76$) y verificó energía nula en $\varepsilon = 0$.

---

## 2. Apéndice Técnico A — Volumen de Datos Reales Procesados

| Fuente / Observatorio | Registros / Barridos | Bytes Locales | Resolución / Banda | Uso Experimental |
|---|---|---|---|---|
| Breakthrough Listen GBT (ABAC `0011–0014` + `.0002`) | 6 archivos HDF5 | `204,15 MB` | `2,794 Hz` (`18,25 s`) y `1,074 s` (`8418,5–8421,4 MHz`) | `EXP-001`, `EXP-010`, `EXP-018`, `EXP-019`, `EXP-020`, `EXP-022`, `EXP-024` |
| GWOSC LIGO/Virgo (`GW150914` + `GW170814`) | 5 archivos HDF5 (`H1, L1, V1`) | `5,15 MB` | `4096 Hz`, `32 s` cada detector | `EXP-003`, `EXP-009`, `EXP-017` |
| NASA Exoplanet Archive (`pscomppars` + `transitspec`) | 501 mundos + 400 espectros | `0,49 MB` | Parámetros físicos y espectros de transmisión | `EXP-002`, `EXP-013` |
| NOAA SWPC (`F10.7`, `Kp`, `GOES-18 X-rays`) | 123 F10.7 + 56 ventanas 3h | `4,58 MB` | `2800 MHz`, `0,1–0,8 nm`, índice geomagnético | `EXP-023` |
| LOFAR ROAD Zenodo `8028045` | Metadatos + rango HTTP 512 B | `4,4 KB` (`3,95 GB` remotos) | Firma HDF5 verificada por HTTP `Range` | `AXIOM Atlas` |
| Catálogos TAP externos (`SIMBAD`, `Gaia`, `VizieR`) | 3 sondas HTTP | N/A | **Inaccesibles en host** (TLS/503/timeout); registrados sin sustitución sintética | `data/manifest.json` |

## 3. Apéndice Técnico B — Correcciones de Integridad en el Ecosistema

1. `omnisky-miner/modules/triage_nn.py`: Eliminado `train_dummy()`; reemplazado por `AuditedTriageModel` con rechazo de inferencia sin entrenamiento real y calibración Platt (`Brier = 0,1786`).
2. `omnisky-miner/modules/obs_bridge.py`: Eliminadas coordenadas ficticias (`ra=14.2, dec=19.3`) y fórmula geométrica inválida; reemplazado por `AuditedObservationBridge` basado en `Astropy ICRS -> AltAz` en UTC con verificación de horizonte.
3. `omnisky-miner/modules/ipfs_backup.py`: Eliminados CIDs simulados `Qm...`; reemplazado por `AuditedIPFSBackup` con estado explícito (`LOCAL_ARCHIVE_ONLY`, `PUBLISHED_TO_IPFS`, `PUBLISH_FAILED`).
4. `omnisky-miner/modules/sonifier.py`: Eliminado tono senoidal sintético de `440 Hz`; reemplazado por `axiom.sonification` impulsado por la matriz espectral medida y con descargo físico explícito.
5. `AstroControlSim/scripts/web_relay.py`: Reemplazado socket bloqueante y `recv(86)` parcial por `AsyncAstroControlClient` (`asyncio.open_connection` + `readexactly(86)` probado bajo fragmentación TCP de 5–19 bytes).
6. Auditoría adicional: `omnisky-miner/TEMP_CACHE/vlass_sample_4565.fits` resultó ser una placa óptica `UK Schmidt - Doubl` de `1990-12-22` (DSS), no radio VLASS; documentado en `NEGATIVE_RESULTS.md`.
