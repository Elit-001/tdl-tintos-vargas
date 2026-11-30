# Reporte de Inteligencia Agrocomercial y Evidencia Estadística — Etapa E4

* **Observatorio:** **AgroPulse TDL** (*Marketplace B2B de Intermediación Inteligente y Oráculo Agrocomercial de Colima*)
* **Materia Eje:** Análisis Estadístico para Ciencia de Datos (Mtro. Joel) en sinergia con Negocio e Ingeniería
* **Autores:** Oliver Vargas García (*Data Statistician & Quality Lead E4*) y Carlos Daniel Tintos Beltrán (*Data Engineer*)
* **Fecha:** 30 de noviembre de 2026

---

## 1. Síntesis del Universo de Datos Auditados (`N = 960` + `60` Rutas OSRM)

Todas las conclusiones de inteligencia comercial se obtuvieron sobre datos reales verificados sin truncamiento:
* **Series históricas mensuales (`data/oro/dataset_analitico.csv`):** **$960$ registros** (`48` meses continuos `2022-11` a `2026-10` $\times$ `4` cultivos: *Limón Mexicano, Papaya Maradol, Plátano Chiapas y Aguacate Hass* $\times$ `5` centrales oficiales SNIIM: *Colima, Guadalajara, Morelia, CDMX-Iztapalapa y Monterrey*), más boletines diarios vigentes a noviembre de 2026.
* **Cobertura hidroclimática y logística estatal:** **10 municipios oficiales de Colima** (*Colima, Villa de Álvarez, Comala, Cuauhtémoc, Coquimatlán, Ixtlahuacán, Minatitlán, Tecomán, Armería y Manzanillo*) enlazados por carretera pavimentada (`OSRM`) hacia **6 compradores formales reales en OpenStreetMap** (`60` rutas en `data/oro/rutas_flete_colima.csv`).

---

## 2. Evidencia Estadística Consolidada (Entregas E1, E2 y E3)

### 2.1 Pronósticos de Series de Tiempo (`laboratorio/E1_pronosticos.ipynb`)
* En la plaza central de **Colima (`SNIIM DestinoId=80`)** para *Limón Mexicano*, el modelo **Holt-Winters Estacional Aditivo ($s = 12$)** superó a las tres alternativas fuera de muestra (`RMSE = $6.03 MXN/kg`, **`MAPE = 12.22%`** frente a `12.96%` de ARIMA, `13.26%` de SES y `18.63%` de Holt lineal).
* La prueba **Ljung-Box** validó que los residuos son ruido blanco ($p > 0.05$), habilitando intervalos de confianza al $95\%$ y el **Semáforo del Productor** (`tablero/vistas_productor.py`) que anticipa el repunte estacional de invierno-Cuaresma (`enero–marzo`).

### 2.2 Diseño de Experimentos Factorial $2^3$ y Fraccionado $2^{4-1}$ (`laboratorio/E2_diseno_experimentos.ipynb`)
* El ANOVA factorial completo $2^3$ ($N = 32$, $R^2 > 0.96$, cumpliendo normalidad en **Shapiro-Wilk** $p > 0.05$ y homocedasticidad en **Levene** $p > 0.05$) demostró que **consolidar carga en pool multi-productor (Factor $B$)** es la palanca económica dominante (**$+2.36\text{ MXN/kg}$**, $p < 0.0001$).
* La interacción positiva **`Distancia × Volumen` ($A \times B = +0.68\text{ MXN/kg}$, $p < 0.001$)** probó que compartir unidad vehicular amortigua el sobrecosto carretero desde municipios distantes (*Minatitlán* a $59.5\text{ km}$ o *Ixtlahuacán* a $37.0\text{ km}$).
* La fracción mitad $2^{4-1}$ de **Resolución IV ($I = ABCD$, generador $D = ABC$)** aisló sin confusión el premio comercial del canal Hipermercado Retail (**$+0.96\text{ MXN/kg}$**, $p < 0.0001$).

### 2.3 Análisis Multivariado PCA y MANOVA (`laboratorio/E3_multivariado_pca_manova.ipynb`)
* Tras rechazar contundentemente esfericidad de **Bartlett** ($p < 0.0001$), el **PCA** sobre $8$ variables cuantitativas retuvo $4$ componentes con $\lambda > 1.0$ (**Criterio de Kaiser**) que explican exactamente el **$80.00\%$ de la varianza total** (`PC1 = 28.29%` Densidad de Valor, `PC2 = 23.07%` Régimen Hidroclimático, `PC3 = 15.33%` Fricción Logística, `PC4 = 13.31%` Volatilidad).
* El **MANOVA bifactorial** rechazó $H_0$ en los cuatro estadísticos clásicos ($p < 0.0001$): `cultivo` ($\Lambda_{\text{Wilks}} = 0.2825, F = 126.53$), `central_abasto` ($\Lambda_{\text{Wilks}} = 0.0134, F = 554.52$) e interacción `cultivo × central_abasto` ($\Lambda_{\text{Wilks}} = 0.4674, F = 16.42$).

---

## 3. Reglas Prescriptivas de Negocio para el Productor de Colima

| Cultivo | Boletín Vigente Colima (`2026-11-24`) | Pago Estimado Coyote (`-38%`) | Estrategia Óptima Dictada por AgroPulse TDL |
| :--- | :---: | :---: | :--- |
| **Limón Mexicano** | `$21.00 / kg` | `$13.02 / kg` | Consolidar rejas de `20 kg` en *Bodega Aurrera Tecomán* (`1.84 km`) o *Walmart Colima* (`+$6.20/kg` extra libre vs. coyote). |
| **Papaya Maradol** | `$18.00 / kg` | `$11.16 / kg` | Embarcar temprano en pool local para minimizar merma térmica y capturar `+$5.10/kg` extra en Colima o Guadalajara. |
| **Plátano Chiapas** | `$17.00 / kg` | `$10.54 / kg` | Consolidar ruta costera en *Soriana Híper Manzanillo* (`11.58 km`) evitando fletes largos que erosionan margen relativo. |
| **Aguacate Hass** | `$52.00 / kg` | `$32.24 / kg` | Bajar cosecha de *Comala, Cuauhtémoc y Minatitlán* hacia *Walmart Colima* (`spread` local óptimo de `$11.12–$11.83/kg`). |
