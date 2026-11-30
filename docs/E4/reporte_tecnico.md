# Manual Técnico de Arquitectura, Reproducción y Operación — Etapa E4

* **Observatorio:** **AgroPulse TDL** (*Marketplace B2B de Intermediación Inteligente y Oráculo Agrocomercial de Colima*)
* **Materia Eje:** Ingeniería de Datos (Mtro. Román) y Calidad en SI (Mtra. Isis)
* **Autores:** Carlos Daniel Tintos Beltrán (*Data Engineer*) y Oliver Vargas García (*Data Statistician & Quality Lead E4*)
* **Fecha:** 30 de noviembre de 2026

---

## 1. Arquitectura Medallion y Trazabilidad Criptográfica (`SHA-256`)

El sistema procesa tres fuentes abiertas mediante módulos desacoplados en español bajo Clean Code (funciones $\le 30$ líneas, tipado explícito y rutas centralizadas en `config.py`):

1. **Capa Bronce (`data/bronce/` + `extractores/`):**
   * `extractor_api_clima.py`: Reanálisis mensual ERA5 (`480` filas = `48 meses × 10 municipios`) y pronóstico diario desde `Open-Meteo`.
   * `extractor_web_precios.py`: Ingesta ética (`ExtractorEtico` con `robots.txt` y pausas) por **ventanas anuales `2022–2026`** desde `SNIIM` (`960` filas mensuales + `20` boletines diarios vigentes en *Colima, Guadalajara, Morelia, CDMX-Iztapalapa y Monterrey*).
   * `extractor_geoespacial.py`: `16` nodos verificados en OpenStreetMap (`10` municipios productores + `6` comercios formales en Colima).
   * Cada archivo crudo se normaliza en `LF` (`\n`) y sella su hash en `<archivo>.meta.json`.
2. **Capa Plata y Cuarentena (`data/plata/`, `data/cuarentena/`):**
   * `puerta_calidad.py`: Contratos `pandera` cacheados en RAM (`0%` borrado silencioso).
   * `limpieza.py`: Diagnóstico MCAR/MAR, *winsorización* matricial Tukey ($1.5 \times \text{IQR}$) en NumPy y escalado Min-Max por grupo.
3. **Capa Oro y Publicado (`data/oro/`, `data/publicado/`):**
   * `geoespacial.py` + `motor_brokerage.py`: `60` rutas carreteras reales `OSRM` + `EPSG:32613` (UTM Zona 13N) y liquidador B2B de kilaje libre con flota escalonada.
   * `integracion.py` + `publicacion.py`: Salida dual CSV (`LF`) + Apache Parquet (`category` / `float32`) bajo licencia abierta **`CC BY 4.0`** con `0%` PII.

---

## 2. Manual Paso a Paso de Reproducción desde Cero para Terceros

### Requisitos Previos
* **Sistema Operativo:** Windows 10/11, Linux (Ubuntu 22.04+) o macOS.
* **Python:** `3.11` o `3.12` y `Git` instalado.

### Comandos Exactos de Instalación y Operación

```bash
# Paso 1. Clonar el repositorio oficial y entrar al directorio
git clone https://github.com/Elit-001/tdl-tintos-vargas.git
cd tdl-tintos-vargas

# Paso 2. Crear entorno virtual limpio e instalar dependencias auditadas (0 CVEs)
python -m venv .venv
# En Windows PowerShell: .\.venv\Scripts\Activate.ps1  |  En Linux/macOS: source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Paso 3. (Opcional) Refrescar captura en vivo desde Open-Meteo, SNIIM y OpenStreetMap
python -m extractores.ejecutar_captura

# Paso 4. Ejecutar el Pipeline Medallion completo en memoria (Bronce -> Plata -> Oro -> Publicado)
python -m pipeline.orquestador_e1

# Paso 5. Reproducir el Benchmark Cuantitativo E3 (calidad/benchmark_e3.csv)
python -m pipeline.benchmark_e3

# Paso 6. Verificar calidad de código, suite completa de pruebas y ciberseguridad
ruff check .
pytest tests/ -v
pip-audit --skip-editable --progress-spinner off

# Paso 7. Levantar el tablero interactivo (Vista Productor + Vista Jurado Técnico)
streamlit run tablero/app.py --server.port 8501
```

---

## 3. Resumen de Desempeño Medido (`calidad/benchmark_e3.csv`)

| Indicador | Antes (E2) | Después (E3/E4) | Mejora Medida |
| :--- | :---: | :---: | :---: |
| **Limpieza en Capa Plata** | `1,006.35 ms` | `386.53 ms` | **`+61.59%`** |
| **Geoespacial UTM + OSRM** | `195.97 ms` | `164.76 ms` | **`+15.93%`** |
| **Tiempo Total del Pipeline** | `2,511.69 ms` | `1,798.78 ms` | **`+28.38%`** |
| **Pico de Memoria RAM** | `5,268.74 KB` | `4,993.57 KB` | **`+5.22%`** |
| **Lecturas de Disco por Corrida** | `13.0` | `3.0` | **`+76.92%`** |
| **Almacenamiento Capa Oro (CSV vs Parquet)** | `513.59 KB` | `85.05 KB` | **`+83.44%`** |
