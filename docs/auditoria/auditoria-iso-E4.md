# Dictamen Final de Auditoría SQA y Certificación Sello TDL — Etapa E4 (ISO/IEC 25010, ISO/IEC 25012 e IEEE 730)

* **Observatorio Auditado:** **AgroPulse TDL** (*Marketplace B2B de Intermediación Inteligente y Oráculo Agrocomercial de Colima*)
* **Etapa de Cierre:** `E4 — Cierre Integral del Proyecto, Empaquetado Ejecutivo y Certificación Sello TDL`
* **Fecha de Auditoría Final:** 30 de noviembre de 2026
* **Esquema de Alternancia de *Quality Lead* (Norma IEEE 730):**
  * `E1`: Carlos Daniel Tintos Beltrán $\rightarrow$ `E2`: Oliver Vargas García $\rightarrow$ `E3`: Carlos Daniel Tintos Beltrán $\rightarrow$ **`E4 (Cierre Final)`: Oliver Vargas García (*Data Statistician & Quality Lead E4*)**
  * **Auditor de Par Técnico en E4:** **Carlos Daniel Tintos Beltrán** (*Data Engineer*)

---

## 1. Evaluación Final del Producto de Software — Norma ISO/IEC 25010

| Característica ISO/IEC 25010 | Subcaracterística | Indicador Auditado en E4 | Meta SQA | Resultado Real Medido | Evidencia en Repositorio | Dictamen |
| :--- | :--- | :--- | :---: | :---: | :--- | :---: |
| **1. Adecuación Funcional** | Completitud y corrección | Cobertura real de los 10 municipios de Colima, 5 plazas SNIIM sin truncar, 60 rutas OSRM y liquidador de kilaje libre | $100\%$ requisitos | **$960$ filas + $60$ rutas + Motor Pool y Vista Productor activos** | [`config.py`](../../config.py), [`motor_brokerage.py`](../../pipeline/motor_brokerage.py) | **CUMPLE** |
| **2. Eficiencia de Desempeño** | Tiempo, RAM, I/O y Disco | Benchmark reproducible Antes (E2) vs. Después (E3/E4) sobre $960$ filas | Mejora $> 15\%$ | **Tiempo: $+28.38\%$ (`1,798.78 ms`); Limpieza: $+61.59\%$; I/O: $-76.92\%$; Parquet: $-83.44\%$** | [`calidad/benchmark_e3.csv`](../../calidad/benchmark_e3.csv) | **CUMPLE** |
| **3. Compatibilidad** | Interoperabilidad multi-OS | CSVs en `LF` (`\n`), Parquet PyArrow, GeoJSON RFC 7946 y binarios protegidos en Git | $0$ bytes `CRLF` | **$0$ `\r\n` en datos + `.gitattributes` blindado (`parquet/pdf/pptx`)** | [`.gitattributes`](../../.gitattributes) | **CUMPLE** |
| **4. Usabilidad** | Inteligibilidad para usuario final | Traducción de modelos a lenguaje rural claro (rejas de `20 kg`, pesos libres vs. coyote y semáforo) | Interfaz dual validada | **Vista Productor (`vistas_productor.py`) + Vista Jurado (`app.py`)** | [`tablero/vistas_productor.py`](../../tablero/vistas_productor.py) | **CUMPLE** |
| **5. Fiabilidad** | Disponibilidad operativa | $A = \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}}$ sobre el historial completo de `bitacora_captura.csv` | $\ge 95.0\%$ | **$99.92\%$** ($497.01\text{ h}$ continuas y $57$ ejecuciones exitosas) | [`calidad/bitacora_captura.csv`](../../calidad/bitacora_captura.csv) | **CUMPLE** |
| **6. Seguridad** | Integridad y vulnerabilidades | Escaneo `gitleaks`, auditoría `pip-audit`, $0\%$ PII y firmas `SHA-256` sincronizadas en cron | $0$ CVEs / $0$ secretos | **$0$ vulnerabilidades CVE, $0$ secretos, $0$ PII y `100%` match SHA-256** | [`.github/workflows/captura_diaria.yml`](../../.github/workflows/captura_diaria.yml) | **CUMPLE** |
| **7. Mantenibilidad** | Modularidad y pruebas | Clean Code SRP ($\le 30$ líneas), `ruff check .` y suite acumulada `pytest` E0–E4 | $0$ errores / $100\%$ tests | **$0$ infracciones `ruff` + suite completa `pytest` en verde** | [`tests/test_entrega_e4.py`](../../tests/test_entrega_e4.py) | **CUMPLE** |
| **8. Portabilidad** | Reutilización por terceros | Manual paso a paso desde cero + Reporte PDF editorial + paquete abierto `CC BY 4.0` | Reproducible en $< 5$ min | **[`docs/reporte-final.pdf`](../reporte-final.pdf) + [`data/publicado/`](../../data/publicado)** | [`docs/E4/reporte_tecnico.md`](../E4/reporte_tecnico.md) | **CUMPLE** |

---

## 2. Cálculo Final Acumulado de Fiabilidad Operativa (`MTBF`, `MTTR` y Disponibilidad)

A partir de los registros reales de [`calidad/bitacora_captura.csv`](../../calidad/bitacora_captura.csv) entre el arranque del monitoreo (`2026-11-07T00:53:54Z`) y el último corte sincronizado (`2026-11-27T17:54:26Z`), el observatorio acumula **$497.01\text{ horas}$** ($20.71\text{ días}$) de operación continua con **$57$ ejecuciones exitosas** registradas en `api_open_meteo_clima`, `web_sniim_precios` y `api_osm_geoespacial`, conservando un único incidente histórico de red reparado en $0.40\text{ horas}$ ($24\text{ min}$):

$$\text{MTBF} = \frac{497.01 - 0.40}{1} = \mathbf{496.61\text{ horas}}, \qquad \text{MTTR} = \mathbf{0.40\text{ horas}}, \qquad A = \frac{496.61}{496.61 + 0.40} = \mathbf{99.92\%}$$

---

## 3. Evaluación Final de Calidad de Datos — Norma ISO/IEC 25012

| Dimensión ISO/IEC 25012 | Verificación Ejecutada sobre `data/oro/` y `data/publicado/` | Resultado | Estado |
| :--- | :--- | :---: | :---: |
| **Exactitud y Actualidad** | Descarga anualizada `2022–2026` del SNIIM sin truncamiento de 1,000 filas; boletines diarios vigentes a noviembre de 2026 en las 5 plazas | **$0$ series truncadas / $0$ topes falsos de $65\%$** | **CERTIFICADO** |
| **Completitud** | Conteo de celdas vacías en `dataset_analitico.csv` ($960 \times 41$) y `agropulse_colima_curado.csv` ($960 \times 27$) | **$100.0\%$ ($0$ nulos)** | **CERTIFICADO** |
| **Consistencia Geográfica** | Verificación física en OpenStreetMap de los 10 municipios y los 6 comercios formales en Colima + plaza oficial `Morelia` (`DestinoId=160`) | **$60/60$ rutas viales OSRM válidas** | **CERTIFICADO** |
| **Credibilidad y Trazabilidad** | Validación binaria de `linaje_sha256_bronce` contra `data/bronce/*.meta.json` en cada ejecución de `pytest` | **$100.0\%$ coincidencia SHA-256** | **CERTIFICADO** |
| **Confidencialidad y Licencia** | Escaneo automático anti-PII y texto legal `CC BY 4.0` + *Datasheet* estandarizado | **$0\%$ PII + Licencia Abierta activa** | **CERTIFICADO** |

---

## 4. Consolidado Final de Métricas PSP del Equipo (`E0` – `E4`)

| Integrante | Rol Principal | Sesiones PSP | Tiempo Neto Efectivo | Defectos Detectados y Eliminados | Tiempo de Corrección | Defectos Residuales en Producción |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Carlos Daniel Tintos Beltrán** | *Data Engineer* (`QL` en E1 y E3) | `23` | **`54.42 h`** (`3,265 min`) | `18` | `276 min` (`15.3 min/def`) | **`0`** |
| **Oliver Vargas García** | *Data Statistician* (`QL` en E0, E2 y E4) | `21` | **`50.08 h`** (`3,005 min`) | `16` | `258 min` (`16.1 min/def`) | **`0`** |
| **TOTAL EQUIPO TDL** | **Cobertura Integral 3 Materias** | **`44`** | **`104.50 h` (`6,270 min`)** | **`34` (`100%` corregidos)** | **`534 min`** | **`0` (`100%` Yield pre-entrega)** |

---

## 5. Dictamen Oficial de Otorgamiento del Sello TDL

Habiendo comprobado el cumplimiento estricto del Plan SQA IEEE 730, disponibilidad operativa real de **$99.92\%$**, `0` errores de estilo en `ruff`, `100%` de pruebas automatizadas aprobadas en `pytest` (incluyendo validación de entregables E4), `0` vulnerabilidades en `pip-audit`, trazabilidad criptográfica `SHA-256` ininterrumpida y usabilidad validada para productores rurales de Colima, el *Quality Lead* de cierre emite **DICTAMEN FAVORABLE DE CERTIFICACIÓN SELLO TRUSTED DATA LAB (SELLO TDL — ETAPA FINAL E4)**.
