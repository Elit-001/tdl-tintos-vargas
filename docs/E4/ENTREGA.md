# Ficha Oficial de Entrega Final — Etapa E4 (Cierre Integral, Sello TDL y Demo Day)

* **Nombre del Observatorio:** **AgroPulse TDL** (*Marketplace B2B de Intermediación Inteligente y Oráculo Agrocomercial de Colima*)
* **Etapa:** `E4 — Cierre del Proyecto Integrador, Reporte Ejecutivo y Presentación ante Panel Externo`
* **Fecha de cierre:** 30 de noviembre de 2026 (Demo Day: miércoles 2 de diciembre de 2026)
* **Equipo Desarrollador y Alternancia SQA:**
  * **Carlos Daniel Tintos Beltrán** — *Data Engineer* (Arquitectura Medallion `Bronce → Publicado`, extracción anualizada SNIIM, ruteo OSRM de 60 rutas, motor `motor_brokerage.py`, Vista Productor y manual de reproducción)
  * **Oliver Vargas García** — *Data Statistician & Quality Lead (E4)* (Alineación y validación de notebooks estadísticos E1–E3 sobre $N=960$, auditoría final Sello TDL `auditoria-iso-E4.md`, modelo de sostenibilidad y guion de Demo Day)

---

## Resumen Ejecutivo de Cierre (3 líneas)

**AgroPulse TDL** culmina su desarrollo integrando datos 100% reales y auditados de **los 10 municipios de Colima**, **5 centrales mayoristas oficiales del SNIIM** (*Colima, Guadalajara, Morelia, CDMX-Iztapalapa y Monterrey*, **$960$ registros mensuales** sin truncamiento más boletines diarios vigentes) y **60 rutas carreteras reales OSRM** hacia **6 comercios verificados en OpenStreetMap**, operando un motor dinámico de consolidación en rejas de $20\text{ kg}$ o kilaje libre que eleva entre **+35% y +48%** el ingreso libre del agricultor frente al coyote. La plataforma combina una **Vista en Lenguaje Claro para el Productor** ([`tablero/vistas_productor.py`](../../tablero/vistas_productor.py)) con pronósticos **Holt-Winters** (`MAPE = 12.22%` en Colima), diseño factorial $2^3/2^{4-1}$ y análisis multivariado **PCA + MANOVA** ($p < 0.0001$). Todo el producto queda certificado con el **Sello TDL** tras registrar **$99.92\%$ de disponibilidad operativa** ($497.01\text{ h}$), mejora de **$+28.38\%$** en velocidad del pipeline, **$0$ vulnerabilidades CVE** y paquete completo de transferencia tecnológica y Demo Day.

---

## Índice de Entregables Oficiales de Cierre (Etapa E4)

| Eje Curricular TDL | Entregable Oficial | Ubicación Exacta en el Repositorio | Estado |
| :--- | :--- | :--- | :---: |
| **Integral (3 Materias)** | **Reporte Técnico Ejecutivo Editorial (PDF)** | [`docs/reporte-final.pdf`](../reporte-final.pdf) | **COMPLETO** |
| **Demo Day (Panel Externo)** | **Presentación Visual 16:9 (PDF y PowerPoint)** | [`docs/presentaciones/presentacion_demo_day.pdf`](../presentaciones/presentacion_demo_day.pdf) y [`.pptx`](../presentaciones/presentacion_demo_day.pptx) | **COMPLETO** |
| **Demo Day (Panel Externo)** | **Guion Cronometrado 7:00 min + 12 Preguntas Jurado** | [`docs/presentaciones/guion_pitch_7min.md`](../presentaciones/guion_pitch_7min.md) | **COMPLETO** |
| **Ingeniería de Datos** | **Manual Técnico de Reproducción y Operación** | [`docs/E4/reporte_tecnico.md`](reporte_tecnico.md) y [`README.md`](../../README.md) | **COMPLETO** |
| **Análisis Estadístico** | **Reporte de Inteligencia + Notebooks E1–E3 Alineados** | [`docs/E4/reporte_inteligencia.md`](reporte_inteligencia.md) y [`laboratorio/`](../../laboratorio) | **COMPLETO** |
| **Calidad en SI (SQA)** | **Auditoría Final ISO 25010/25012 y Dictamen Sello TDL** | [`docs/auditoria/auditoria-iso-E4.md`](../auditoria/auditoria-iso-E4.md) | **COMPLETO** |
| **Aprendizaje y PSP** | **Relatoría Final E4 + Bitácoras PSP (`104.50 h` / `34` def.)** | [`docs/relatoria-E4.md`](../relatoria-E4.md) y [`calidad/`](../../calidad) | **COMPLETO** |
| **Pruebas Automatizadas** | **Suite de Validación E4 + Blindaje Binario Git** | [`tests/test_entrega_e4.py`](../../tests/test_entrega_e4.py) y [`.gitattributes`](../../.gitattributes) | **COMPLETO** |

---

## Checklist de Verificación Pre-Demo Day

- [x] **Cero datos truncados o ficticios:** 10 municipios de Colima, 5 plazas oficiales SNIIM (`Colima` y `Morelia` incluidas) y 6 comercios reales verificados en OpenStreetMap.
- [x] **Usabilidad rural validada:** Calculadora en rejas de `20 kg` o kilos libres, semáforo agroclimático sencillo y desglose peso por peso en `http://localhost:8501`.
- [x] **Reproducibilidad y CI/CD blindados:** `.github/workflows/captura_diaria.yml` sincroniza `data/publicado/` con hashes `SHA-256` en `LF`, `ruff check .` limpio, `pytest` al `100%` y `pip-audit` con `0` CVEs.
