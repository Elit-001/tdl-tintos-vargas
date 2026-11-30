# Guion Oficial de Pitch Cronometrado (7:00 Minutos Exactos) — Demo Day TDL

* **Proyecto:** **AgroPulse TDL** — *Marketplace B2B de Intermediación Inteligente y Oráculo Agrocomercial para los 10 Municipios de Colima*
* **Evento:** Demo Day / Evaluación Final ante Panel Externo — Miércoles 2 de diciembre de 2026
* **Duración estricta:** `07:00` minutos (`420` segundos) + Sesión de preguntas del jurado
* **Distribución de voz equitativa:**
  * **Carlos Daniel Tintos Beltrán (*Data Engineer*):** `03:30` min (Gancho inicial, Arquitectura Medallion + OSRM, Optimización E3 y Demo en Vivo de la Vista Productor)
  * **Oliver Vargas García (*Data Statistician & Quality Lead E4*):** `03:30` min (Evidencia Estadística E1–E3, Certificación SQA / Sello TDL, Modelo de Negocio y Cierre)

---

## 1. Escaleta Cronometrada Segundo a Segundo (`00:00` – `07:00`)

### `[00:00 – 00:45]` Diapositiva 1 — Portada y El Problema de Dinero en el Campo de Colima *(Habla: Carlos — 45s)*
> *"Buenas tardes al jurado. En los 10 municipios de Colima, miles de pequeños productores de limón, papaya, plátano y aguacate cosechan entre 3 y 20 rejas por corte. Como no llenan solos un camión para venderle a Walmart o Soriana, terminan entregando su fruta a pie de huerta al intermediario informal —el coyote—, quien les castiga hasta el **38% del valor oficial**. Al mismo tiempo, Secretaría de Economía en el SNIIM, los satélites climáticos ERA5 y OpenStreetMap publican datos diarios gratuitos, pero ningún agricultor toma decisiones leyendo tablas crudas ni intervalos estadísticos. Por eso construimos **AgroPulse TDL**: un motor de acopio colaborativo y oráculo agrícola auditado que convierte datos públicos en **pesos libres en la mano del productor**."*

### `[00:45 – 01:30]` Diapositiva 2 y 3 — Arquitectura Medallion Ética y Cobertura Estatal Real *(Habla: Carlos — 45s)*
> *"Para que ninguna cifra fuera inventada, construimos un pipeline Medallion automatizado de cuatro capas (`Bronce → Plata → Oro → Publicado`). Nuestra clase `ExtractorEtico` verifica `robots.txt`, respeta pausas y descarga por ventanas anuales `2022–2026` las cotizaciones reales del **SNIIM** sin caer en su tope de mil filas, cubriendo **5 plazas oficiales** —incluyendo **Colima** y **Morelia**— con **960 registros mensuales** y boletines diarios vigentes. Cruzamos esto con clima satelital **Open-Meteo ERA5** en **los 10 municipios de Colima** y calculamos con **OSRM y GeoPandas UTM Zona 13N** las **60 rutas carreteras reales** hacia **6 comercios físicos verificados** en el estado: Mercado Constitución, Walmart Colima, Soriana Villa de Álvarez, Bodega Aurrera Tecomán, Mi Bodega Aurrera Armería y Soriana Manzanillo. Cada archivo lleva sello criptográfico **SHA-256** en formato LF y validación `pandera` con cero borrado silencioso."*

### `[01:30 – 02:10]` Diapositiva 4 — Optimización E3 y Bien Público Abierto `CC BY 4.0` *(Habla: Carlos — 40s)*
> *"En la etapa E3 perfilamos el sistema con `perf_counter` y `tracemalloc`: eliminamos bucles `.iterrows()`, vectorizamos el filtrado IQR y Min-Max en NumPy, cacheamos hashes SHA-256 en RAM y exportamos en Apache Parquet. Resultado medido: redujimos el tiempo de limpieza en **61.59%**, el pipeline completo en **28.38%**, las lecturas de disco de **13 a solo 3 (-76.92%)** y el peso en disco en **83.44%**. Además, liberamos `agropulse_colima_curado` con cero datos personales bajo licencia **CC BY 4.0** y su *Datasheet* internacional."*

### `[02:10 – 03:20]` Diapositiva 5 — Evidencia Estadística Consolidada (E1, E2 y E3) *(Habla: Oliver — 70s)*
> *"Gracias, Carlos. Todo el motor de decisiones descansa en tres estudios estadísticos reproducibles sobre los **960 registros reales**:*
> *1. **Series de Tiempo (E1):** Comparamos cuatro modelos fuera de muestra; **Holt-Winters Estacional Aditivo ($s=12$)** resultó ganador en la plaza de Colima con **RMSE de $6.03/kg y MAPE de 12.22%**, residuos ruido blanco en Ljung-Box ($p > 0.05$), anticipando los repuntes de invierno-Cuaresma para alimentar nuestro semáforo de cosecha.*
> *2. **Diseño de Experimentos Factorial $2^3$ y Fraccionado $2^{4-1}$ Resolución IV (E2):** Demostramos con $R^2 > 0.96$ y supuestos validados en Shapiro-Wilk y Levene que el factor dominante es **consolidar carga en pool ($+2.36\text{ MXN/kg}$, $p < 0.0001$)**, y que la interacción positiva `Distancia × Volumen` ($+0.68\text{ MXN/kg}$) amortigua el flete desde municipios lejanos como Minatitlán o Ixtlahuacán.*
> *3. **Análisis Multivariado PCA y MANOVA (E3):** Tras rechazar esfericidad de Bartlett ($p < 0.0001$), cuatro componentes con eigenvalor mayor a 1 concentran exactamente el **80.00% de la varianza**. El MANOVA bifactorial rechazó $H_0$ con **$p < 0.0001$** ($\Lambda_{\text{Wilks}} = 0.0134$ en centrales y $0.4674$ en interacción), probando matemáticamente que en limón, papaya y plátano conviene consolidar entregas locales en Colima antes que pulverizar envíos largos."*

### `[03:20 – 04:40]` Diapositiva 7 — DEMO EN VIVO (`localhost:8501`): Del Productor al Jurado *(Habla: Carlos — 80s)*
*(Guía exacta de clics en pantalla abierta en `http://localhost:8501`):*
1. **Clic 1 (Pestaña 1 activa por defecto — `🌾 1. Soy Productor`):**
   * *"Veámoslo funcionando en vivo. Un productor no quiere ver gráficas de eigenvalores: quiere cuentas claras. Seleccionamos **Limón Mexicano**, municipio **Tecomán**, **Rejas de 20 kg** y anotamos **10 rejas** (200 kilos) rumbo a **Walmart Colima**."*
2. **Clic 2 (Señalar Semáforo + 3 Tarjetas Grandes):**
   * *"Al instante, usando el boletín oficial SNIIM vigente de Colima (`$21.00/kg`) y el clima actual de Tecomán, el semáforo le da un consejo en español llano y tres números grandes: cuánto le daría el coyote en la huerta (**$2,604 pesos**) contra lo que recibe **libre en su mano con AgroPulse**, ganando más de **$1,200 pesos extra** en un solo corte."*
3. **Clic 3 (Abrir desplegable `🔍 Ver cuenta clara peso por peso` y pulsar `➕ Dejar anotada mi cosecha`):**
   * *"Aquí ve peso por peso adónde va cada centavo: precio formal, merma por calor, su parte del Camión Rabón compartido con otros vecinos y la comisión del 8.5% solo si vende. Al pulsar el botón, sus 10 rejas se suman en vivo al camión."*
4. **Clic 4 (Cambiar rápido a Pestaña 2 `📈 Pronósticos` y Pestaña 3 `🗺️ Mapa de Carreteras y Auditoría`):**
   * *"Y para el panel evaluador o gerentes de acopio, las pestañas 2 y 3 muestran en vivo las bandas al 95% de confianza, el mapa de las 60 rutas carreteras reales en Colima, la auditoría de boletines SNIIM y el botón de descarga abierta `CC BY 4.0`."*

### `[04:40 – 05:35]` Diapositiva 6 — Aseguramiento de Calidad SQA y Sello TDL *(Habla: Oliver — 55s)*
> *"Como Quality Lead de cierre en E4, auditamos el producto bajo **IEEE 730, ISO/IEC 25010 e ISO/IEC 25012**. En **497.01 horas** de operación continua monitoreada en `bitacora_captura.csv` con **57 ejecuciones exitosas**, logramos un **MTBF de 496.61 horas**, **MTTR de 0.40 horas** y una **disponibilidad real de 99.92%** (meta $\ge 95\%$). Nuestro pipeline de GitHub Actions ejecuta en cada cambio `ruff` con **0 errores**, **19 pruebas automatizadas en `pytest` al 100%**, `gitleaks` con **0 secretos** y `pip-audit` con **0 vulnerabilidades CVE**, además de sincronizar diariamente `data/publicado/` con hashes SHA-256 verificados. Con 34 defectos registrados y corregidos en nuestras bitácoras PSP antes de producción, el observatorio cumple íntegramente los criterios del **Sello TDL**."*

### `[05:35 – 06:30]` Diapositiva 8 — Modelo de Negocio, Costo Cero de Infraestructura y Escalabilidad *(Habla: Oliver — 55s)*
> *"¿Cómo se sostiene financieramente AgroPulse sin cobrarle un peso de suscripción al campesino? Operamos como **broker digital colaborativo**: retenemos únicamente una comisión transparente del **8.5% sobre lote efectivamente vendido**, solo cuando nuestro motor confirma que el pago neto al productor supera al coyote. En un solo Camión Rabón consolidado de 1,200 kg de limón hacia Walmart Colima, los productores ganan más de **$7,500 MXN adicionales** frente al coyote y AgroPulse genera **~$2,200 MXN brutos por viaje**. Como nuestra infraestructura corre sobre APIs públicas abiertas, OSRM y GitHub Actions, nuestro costo fijo de servidor es prácticamente **cero**, alcanzando punto de equilibrio con apenas **4 viajes consolidados al mes** y listo para escalar a Michoacán y Jalisco."*

### `[06:30 – 07:00]` Diapositiva 9 — Cierre e Impacto Regional *(Habla: Oliver 15s + Carlos 15s)*
* **Oliver (`06:30 – 06:45`):** *"AgroPulse TDL demuestra que la ingeniería de datos rigurosa, la inferencia estadística y el aseguramiento de calidad ISO no tienen por qué quedarse en un paper académico."*
* **Carlos (`06:45 – 07:00`):** *"Cuando traducimos esa ciencia a rejas de 20 kilos, rutas reales de Colima y cuentas claras, la tecnología deja de intimidar al productor y empieza a defender el valor de su trabajo. Muchas gracias; estamos listos para sus preguntas."*

---

## 2. Plan B Operativo (Contingencia Total Sin Internet en el Salón)

1. **Tablero 100% Funcional Offline:** `tablero/app.py` lee directamente las capas locales selladas (`data/oro/dataset_analitico.csv`, `data/oro/rutas_flete_colima.csv`, `data/bronce/precios_captura_diaria.csv` y `data/publicado/agropulse_colima_curado.csv`). **No requiere internet** para calcular pronósticos, liquidar pools ni graficar rutas durante la demo.
2. **Pre-arranque antes de pasar al frente:** Dejar levantado `streamlit run tablero/app.py --server.port 8501` en la laptop 5 minutos antes del turno con las 3 pestañas ya precargadas.
3. **Respaldo estático inmediato:** Si fallara el navegador local, mostrar directamente las gráficas reales de alta resolución ya incrustadas en `docs/presentaciones/presentacion_demo_day.pdf` y `docs/reporte-final.pdf`.

---

## 3. Banco de 12 Preguntas Cruzadas del Jurado (Con Respuestas Contundentes)

### Bloque A — Ingeniería de Datos y Arquitectura (Mtro. Román / Panel Externo)

1. **¿Qué pasa si mañana se cae el portal del SNIIM o cambia su tabla HTML?**
   * **Respuesta:** `extractor_web_precios.py` captura la excepción en `ExtractorEtico`, conserva el caché real validado en Capa Bronce sin corromper archivos, registra el evento en `calidad/bitacora_captura.csv` para cálculo honesto de MTTR y, si llegara algún valor corrupto o negativo, `puerta_calidad.py` con `pandera` lo desvía automáticamente a `data/cuarentena/` con `motivo_rechazo` explícito (`0%` borrado silencioso).
2. **Detectaron un truncamiento de 1,000 filas en el SNIIM. ¿Cómo lo resolvieron técnicamente?**
   * **Respuesta:** El endpoint ASPX del SNIIM corta silenciosamente respuestas mayores a 1,000 renglones aunque se pidan 1,500. Re-arquitecturamos `descargar_serie_real_sniim()` para iterar por **ventanas anuales independientes (`2022` a `2026`)**, consolidar múltiples orígenes diarios por mediana y completar claves equivalentes tempranas, logrando las **20 series completas (`960` meses) y boletines vigentes de noviembre de 2026**.
3. **¿Cómo garantizan que nadie alteró manualmente un precio entre Capa Bronce y el dataset publicado?**
   * **Respuesta:** Cada archivo en `data/bronce/` genera al descargarse una ficha `<archivo>.meta.json` con su hash criptográfico `SHA-256` normalizado en saltos `LF`. Ese hash viaja en `linaje_sha256_bronce` hasta `data/oro/` y `data/publicado/`, y `test_preservacion_linaje_sha256_lf_y_equivalencia_oro_publicado` recalcula el hash binario en cada corrida de CI/CD.
4. **¿Las distancias entre municipios y supermercados son líneas rectas o carreteras reales?**
   * **Respuesta:** Son **distancias viales reales por carretera pavimentada** consultadas en `OSRM Driving Table API` (`router.project-osrm.org`) sobre cartografía de OpenStreetMap para las **60 combinaciones** (`10 municipios × 6 comercios reales de Colima`), manteniendo reproyección métrica `EPSG:32613` (UTM Zona 13N) como respaldo determinista offline.

### Bloque B — Análisis Estadístico para Ciencia de Datos (Mtro. Joel / Panel Externo)

5. **En el pronóstico de precios reales el MAPE en Colima es `12.22%`. ¿Es suficientemente preciso para operar?**
   * **Respuesta:** Sí. En series reales de perecederos agrícolas sin suavizado artificial —sujetas a huracanes y choques de oferta—, un MAPE menor a `15%` a 6 meses es alta precisión econométrica. Además, no tomamos decisiones con el punto aislado: usamos el **intervalo de confianza al 95%** validado con residuos ruido blanco en **Ljung-Box ($p > 0.05$)**.
6. **¿Por qué usaron una fracción $2^{4-1}$ con generador $D = ABC$ en E2 en lugar de un diseño de Resolución III?**
   * **Respuesta:** Porque un generador $D = AB$ daría Resolución III y confundiría efectos principales con interacciones dobles clave como `Distancia × Volumen` ($AB$). Con **$D = ABC$ (Resolución IV, $I = ABCD$)**, los 4 efectos principales quedan 100% libres de alias con interacciones de dos factores usando la mitad de corridas.
7. **¿Por qué era indispensable aplicar MANOVA en E3 en lugar de cuatro ANOVAs separados?**
   * **Respuesta:** Porque precio mayorista, volatilidad, flete y margen porcentual están correlacionados ($\chi^2$ de Bartlett altamente significativa, $p < 0.0001$). Cuatro ANOVAs independientes inflarían el error Tipo I ($\alpha$ global $> 18.5\%$); MANOVA controla la covarianza conjunta y confirmó significancia simultánea con $\Lambda_{\text{Wilks}} = 0.4674$ ($p < 0.0001$) en la interacción `cultivo × central`.
8. **¿Cómo se conectan matemáticamente el PCA y los pronósticos con la Vista Productor?**
   * **Respuesta:** El modelo ganador de E1 proyecta el precio del próximo mes en Colima para activar el **Semáforo de Cosecha** (*vender hoy vs. esperar en árbol*), mientras que las relaciones de flete, calor (`temperatura_max_c`) y volumen demostradas en E2 y E3 parametrizan la función de merma térmica y liquidación en `pipeline/motor_brokerage.py`.

### Bloque C — Calidad SQA, Ética y Modelo de Negocio (Mtra. Isis / Panel Externo)

9. **¿De dónde sale exactamente su disponibilidad operativa de `99.92%`?**
   * **Respuesta:** Directamente de la telemetría real en `calidad/bitacora_captura.csv`: acumula **497.01 horas** continuas desde el 7 de noviembre con **57 ejecuciones exitosas** y un único incidente histórico de red reparado en `0.40 horas` (`24 min`). Aplicando $A = \text{MTBF} / (\text{MTBF} + \text{MTTR}) = 496.61 / 497.01 = \mathbf{99.92\%}$, superamos por casi 5 puntos la meta IEEE 730 del `95%`.
10. **¿Qué pasa si entre tres productores solo juntan 120 kg para ir desde Minatitlán hasta Colima?**
    * **Respuesta:** El motor no los engaña: `motor_brokerage.py` calcula el flete real de la Pickup, detecta cuando `pago_neto_productor_kg <= pago_coyote_kg` y dispara una **alerta preventiva** recomendando esperar más rejas vecinas antes de despachar el vehículo para que el flete no se coma su ganancia.
11. **¿Cómo cumplen la Ley de Protección de Datos Personales (LFPDPPP) si registran ofertas de productores?**
    * **Respuesta:** Aplicamos privacidad por diseño: todas las capas de datos (`bronce` a `publicado`) operan con identificadores anónimos de lote y cabeceras municipales públicas (`0%` nombres, teléfonos, RFC o coordenadas de parcelas privadas), verificado automáticamente con expresiones regulares anti-PII en `tests/test_pipeline_e3.py`.
12. **¿Quién paga la comisión del `8.5%` y por qué un productor aceptaría usar AgroPulse?**
    * **Respuesta:** Sale del diferencial mayorista formal logrado al vender directo a cadenas como Walmart o Soriana en lugar del coyote. Mientras el coyote descuenta ~`38%` a pie de huerta, con AgroPulse —aun descontando flete compartido, merma real y el `8.5%` de operación— el productor recibe entre **+35% y +48% más dinero libre en mano**, sin pagar mensualidades ni arriesgar nada si no se cierra el viaje.
