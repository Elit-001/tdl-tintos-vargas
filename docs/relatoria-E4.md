# Relatoría Final de Cierre y Aprendizaje — Etapa E4 (Rumbo al Demo Day y Sello TDL)

* **Observatorio:** **AgroPulse TDL** (*Marketplace B2B de Intermediación Inteligente y Oráculo Agrocomercial de Colima*)
* **Etapa:** `E4 — Cierre Integral del Proyecto, Empaquetado Ejecutivo, Auditoría Final Sello TDL y Demo Day`
* **Autores:** Carlos Daniel Tintos Beltrán (*Data Engineer*) y Oliver Vargas García (*Data Statistician & Quality Lead E4*)
* **Fecha:** 30 de noviembre de 2026

---

## 1. Evolución Real del Proyecto (`E0` $\rightarrow$ `E4`)

Lo que inició en **E0** como un observatorio exploratorio acotado a tres municipios costeros (*Tecomán, Armería y Manzanillo*) evolucionó a lo largo de cuatro entregas auditadas hasta convertirse en una plataforma agrocomercial completa y verificable para **los 10 municipios del estado de Colima**:

* **De `E0–E1` (Cimientos y Pronósticos):** Establecimos la extracción ética con `ExtractorEtico`, la puerta de calidad `pandera` sin borrado silencioso hacia `data/cuarentena/`, la limpieza estadística y los primeros pronósticos ARIMA/Holt-Winters automatizados con GitHub Actions.
* **De `E2–E3` (Geoespacial, Vectorización y Datos Abiertos):** Incorporamos reproyección métrica `EPSG:32613` (UTM Zona 13N), linaje criptográfico `SHA-256` extremo a extremo, vectorización matricial NumPy con mejora medida en `calidad/benchmark_e3.csv` (`+28.38%` en velocidad global, `-76.92%` en lecturas de disco y `-83.44%` en almacenamiento Parquet) y liberación pública bajo licencia `CC BY 4.0`.
* **En `E4` (Auditoría de Realismo, Lenguaje Claro y Cierre Integral):** Sometimos todo el proyecto a una autocrítica rigurosa desde la perspectiva de un agricultor real de Colima y de un jurado externo, expandiendo la cobertura a los **10 municipios**, **5 plazas oficiales del SNIIM** (*Colima, Guadalajara, Morelia, CDMX-Iztapalapa y Monterrey*, `960` filas), **6 comercios físicos verificados en OpenStreetMap**, **60 rutas carreteras reales con OSRM**, un motor dinámico de kilaje libre (`pipeline/motor_brokerage.py`) y la nueva **Vista para el Productor en Lenguaje Claro** (`tablero/vistas_productor.py`).

---

## 2. Cuatro Obstáculos Técnicos Reales Superados

1. **Truncamiento silencioso de 1,000 filas en el portal gubernamental SNIIM:**
   * Al auditar fila por fila `precios_agro_historico_mensual.csv`, descubrimos que consultar cuatro años seguidos en el endpoint ASPX del SNIIM truncaba silenciosamente la tabla HTML a 1,000 registros, dejando meses rellenados con valores fijos y fechas rezagadas. Lo resolvimos dividiendo la ingesta en **ventanas anuales (`2022` a `2026`)**, agrupando orígenes diarios por mediana y calculando el coeficiente de variación mensual real (`CV%`).
2. **Verificación física contra "alucinaciones" geográficas y comerciales:**
   * Durante la revisión crítica detectamos etiquetas genéricas (`"Occidente"`) y nombres de sucursales que no tenían presencia física en el puerto de Manzanillo o que mezclaban giros incompatibles. Validamos cada punto contra `select#ddlDestino` del SNIIM (renombrando `DestinoId=160` a **`Morelia`** e integrando **`Colima`** `DestinoId=80`) y contra **OpenStreetMap Nominatim**, dejando exclusivamente 6 establecimientos reales con coordenadas verificadas.
3. **Colisión multiplataforma `CRLF` vs. `LF` y sincronización de `data/publicado/` en CI/CD:**
   * En Windows, la conversión automática de saltos de línea alteraba los hashes `SHA-256` al correr `pytest` en contenedores Ubuntu de GitHub Actions, y el job cron omitía versionar `data/publicado/`. Blindamos `.gitattributes` (`eol=lf`, `*.parquet binary`, `*.pdf binary`, `*.pptx binary`), forzamos `lineterminator="\n"` e incluimos `data/publicado/` en `.github/workflows/captura_diaria.yml`.
4. **Brecha de usabilidad entre la ciencia de datos y el productor rural:**
   * Comprendimos que mostrar `RMSE`, `MAPE` o cargas factoriales de `PCA` a un pequeño citricultor genera rechazo inmediato. Diseñamos una arquitectura de doble lectura en Streamlit: en primer plano, cuentas en **rejas de 20 kg**, pesos libres en mano contra el coyote y un semáforo sencillo; en segundo plano, toda la evidencia estadística y criptográfica para auditores e investigadores.

---

## 3. Lecciones Aprendidas como Equipo Integrador

* **La calidad de datos (ISO/IEC 25012) vale más que la complejidad del algoritmo:** Ningún modelo ARIMA o MANOVA produce valor real si los datos de entrada están truncados o descontextualizados respecto a la realidad física de Colima.
* **La disciplina PSP e IEEE 730 previene crisis de último minuto:** Alternar formalmente el rol de *Quality Lead* entre Carlos y Oliver y mantener una batería automatizada de **19 pruebas unitarias** nos permitió refactorizar extractores, rutas y tablero manteniendo `99.92%` de disponibilidad y `0` vulnerabilidades CVE.
