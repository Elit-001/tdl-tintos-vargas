"""Pruebas unitarias de la Inteligencia de Cadena Completa y Diseño Visual Agrotech.

Verifica:
1. Cálculo real de Ventana Dorada y riesgo estacional sin nulos desde Capa Oro.
2. Generación de las 3 recomendaciones agronómicas reales desde clima_captura_diaria.csv.
3. Cuadre aritmético exacto y sello SHA-256 en la Hoja de Trato Transparente.
4. Ranking de frescura y merma para los 6 compradores reales de Colima.
5. Importación limpia, íconos SVG válidos y cero emojis en módulos de tablero/.
"""

import re
from pathlib import Path

import pandas as pd

from config import (
    ARCHIVO_CLIMA_DIARIO,
    ARCHIVO_ORO_ANALITICO,
    ARCHIVO_ORO_RUTAS_FLETE,
    ARCHIVO_PRECIOS_DIARIO,
    COMPRADORES_ANCLA_COLIMA,
    NODOS_PRODUCTORES_COLIMA,
    RUTA_RAIZ,
    TIMEOUT_HTTP_SEGUNDOS,
)
from pipeline.inteligencia_cadena import (
    calcular_calendario_estacional,
    comparar_rentabilidad_cultivos_municipio,
    construir_hoja_trato_transparente,
    evaluar_clima_agronomico_municipio,
    evaluar_proveedores_comprador_b2b,
)
from pipeline.motor_brokerage import liquidar_pool_multiproductor
from tablero import estilos, vista_agronomo, vista_comprador, vistas_productor

PATRON_EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002700-\U000027BF\U0001F1E6-\U0001F1FF]"
)


def test_ventana_dorada_y_estacionalidad_sin_nulos() -> None:
    """Comprueba el calendario estacional real de 12 meses para cada cultivo."""
    df_oro = pd.read_csv(ARCHIVO_ORO_ANALITICO)
    df_prec_d = pd.read_csv(ARCHIVO_PRECIOS_DIARIO)
    df_rutas = pd.read_csv(ARCHIVO_ORO_RUTAS_FLETE)

    df_mes, res = calcular_calendario_estacional(df_oro, "Limón Mexicano", "Colima")
    assert len(df_mes) == 12
    assert int(df_mes.isna().sum().sum()) == 0
    assert len(res["ventana_dorada"]) == 3
    assert len(res["meses_riesgo"]) == 3
    assert float(res["mejor_precio_historico_kg"]) >= float(res["piso_historico_kg"])

    df_comp = comparar_rentabilidad_cultivos_municipio(
        df_oro, df_prec_d, df_rutas, "Tecomán"
    )
    assert len(df_comp) == 4
    assert int(df_comp.isna().sum().sum()) == 0


def test_recomendaciones_agronomicas_desde_clima_real() -> None:
    """Valida reglas agronómicas de 7 días y timeout ampliado a 45 segundos."""
    assert TIMEOUT_HTTP_SEGUNDOS >= 45
    df_clima = pd.read_csv(ARCHIVO_CLIMA_DIARIO)
    for muni in ("Tecomán", "Comala", "Manzanillo"):
        diag = evaluar_clima_agronomico_municipio(df_clima, muni)
        assert diag["municipio"] == muni
        recs = diag["recomendaciones"]
        assert len(recs) == 3
        for item in recs:
            assert item["nivel"] in {"optimo", "precaucion", "alerta"}
            assert len(item["titulo"]) > 5 and len(item["accion"]) > 15


def test_hoja_trato_transparente_cuadre_y_sha256() -> None:
    """Verifica cuadre aritmético exacto y código SHA-256 en la Hoja de Trato."""
    df_oro = pd.read_csv(ARCHIVO_ORO_ANALITICO)
    df_rutas = pd.read_csv(ARCHIVO_ORO_RUTAS_FLETE)
    rutas_w = df_rutas[df_rutas["comprador_ancla"] == "Walmart Colima"]
    ofertas = [
        {"id_oferta": "Vecino 1", "municipio": "Tecomán", "calidad": "Primera", "kilos_ofrecidos": 200.0},
        {"id_oferta": "Tu Cosecha", "municipio": "Coquimatlán", "calidad": "Extra", "kilos_ofrecidos": 160.0},
    ]
    df_liq, res = liquidar_pool_multiproductor(ofertas, 21.0, 7.5, 1200.0, rutas_w, 31.0)
    sha_bronce = str(df_oro["linaje_sha256_bronce"].iloc[0])

    texto, df_csv = construir_hoja_trato_transparente(
        df_liq, res, "Limón Mexicano", "Walmart Colima", "2026-11-24", sha_bronce
    )
    assert sha_bronce[:12].upper() in texto
    assert "HOJA DE TRATO TRANSPARENTE" in texto
    suma_libre = round(float(df_csv["Pago Libre AgroPulse (MXN)"].sum()), 2)
    suma_coyote = round(float(df_csv["Pago Coyote (MXN)"].sum()), 2)
    suma_extra = round(float(df_csv["Dinero Extra Rescatado (MXN)"].sum()), 2)
    assert round(suma_libre - suma_coyote, 2) == suma_extra
    assert (df_csv["Sello Verificacion SHA256"] == sha_bronce[:12].upper()).all()


def test_ranking_frescura_para_los_6_compradores_colima() -> None:
    """Comprueba el ranking de los 10 municipios para cada uno de los 6 compradores."""
    df_rutas = pd.read_csv(ARCHIVO_ORO_RUTAS_FLETE)
    df_clima = pd.read_csv(ARCHIVO_CLIMA_DIARIO)
    for comprador in COMPRADORES_ANCLA_COLIMA:
        df_prov, res = evaluar_proveedores_comprador_b2b(df_rutas, df_clima, comprador)
        assert len(df_prov) == len(NODOS_PRODUCTORES_COLIMA)
        assert df_prov["Tiempo en Carretera (min)"].is_monotonic_increasing
        assert (df_prov["Ahorro en Anaquel (%)"] > 0.0).all()
        assert float(res["kilos_fruta_salvados_por_pedido"]) > 0.0


def test_importacion_limpia_svg_y_cero_emojis_en_tablero() -> None:
    """Confirma íconos SVG válidos y ausencia total de emojis en el código UI."""
    assert len(estilos.ICONOS_SVG) >= 9
    for svg in estilos.ICONOS_SVG.values():
        assert svg.startswith("<svg") and svg.endswith("</svg>")
    assert callable(vista_agronomo.renderizar_vista_agronomo)
    assert callable(vista_comprador.renderizar_vista_comprador)
    assert callable(vistas_productor.renderizar_vista_productor_clara)

    for ruta_py in sorted((RUTA_RAIZ / "tablero").glob("*.py")):
        fuente = Path(ruta_py).read_text(encoding="utf-8")
        assert PATRON_EMOJI.search(fuente) is None, f"Emoji residual detectado en {ruta_py.name}"
