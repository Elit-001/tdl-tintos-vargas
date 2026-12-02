"""Pruebas unitarias para el mapa geográfico interactivo CARTO Positron de Colima."""

import pandas as pd
import plotly.graph_objects as go

from config import ARCHIVO_ORO_RUTAS_FLETE
from tablero.mapa_interactivo import construir_mapa_red_logistica_colima


def test_construir_mapa_red_logistica_colima_valido() -> None:
    """Valida estilo carto-positron, 10 municipios con etiqueta y 6 compradores sin texto fijo."""
    df_rutas = pd.read_csv(ARCHIVO_ORO_RUTAS_FLETE)
    fig = construir_mapa_red_logistica_colima(df_rutas)

    assert isinstance(fig, go.Figure)
    layout_dict = fig.to_dict()["layout"]
    assert layout_dict["map"]["style"] == "carto-positron"

    trazas = fig.to_dict()["data"]
    trazas_muni = [t for t in trazas if t.get("name") == "10 Municipios Productores"]
    trazas_comp = [t for t in trazas if t.get("name") == "6 Compradores Formales"]
    trazas_ruta = [t for t in trazas if t.get("mode") == "lines"]

    assert sum(len(t["lat"]) for t in trazas_muni) == 10
    assert all(t["mode"] == "markers+text" for t in trazas_muni)
    assert sum(len(t["lat"]) for t in trazas_comp) == 6
    assert len(trazas_comp) == 1
    assert trazas_comp[0]["mode"] == "markers"
    assert len(trazas_ruta) == 10


def test_mapa_colima_soporta_resaltado_ruta_activa() -> None:
    """Confirma que el mapa resalta una ruta municipio-comprador sin errores."""
    df_rutas = pd.read_csv(ARCHIVO_ORO_RUTAS_FLETE)
    fig = construir_mapa_red_logistica_colima(
        df_rutas,
        municipio_activo="Tecomán",
        comprador_activo="Walmart Colima",
        altura=440,
    )
    assert isinstance(fig, go.Figure)
    assert fig.to_dict()["layout"]["height"] == 440
