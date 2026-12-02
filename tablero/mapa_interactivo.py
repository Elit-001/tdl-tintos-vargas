"""Mapa geográfico interactivo didáctico del Estado de Colima (OSRM + CARTO Positron).

Provee `construir_mapa_red_logistica_colima` y `renderizar_tarjeta_mapa_colima` en Plotly
(`go.Scattermap`) con estilo claro `carto-positron`, 10 rutas óptimas OSRM, etiquetas
sin colisiones únicamente en municipios y tooltips claros en español de campo.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

SUBTITULO_MAPA_ESTATAL: str = (
    "Conecta los 10 municipios productores con los 6 compradores formales. "
    "Pasa el cursor sobre cualquier punto o haz zoom para consultar distancia "
    "por carretera y tiempo de traslado."
)

POSICIONES_ETIQUETA_MUNICIPIO: dict[str, str] = {
    "Comala": "top center",
    "Cuauhtémoc": "middle right",
    "Villa de Álvarez": "middle left",
    "Colima": "bottom right",
    "Coquimatlán": "bottom left",
    "Minatitlán": "top right",
    "Ixtlahuacán": "middle right",
    "Armería": "top left",
    "Tecomán": "bottom right",
    "Manzanillo": "bottom right",
}


def _texto_municipios_asignados(cantidad: int) -> str:
    """Formatea en español cuántos municipios tienen al comercio como destino óptimo."""
    if cantidad == 1:
        return "1 municipio productor"
    if cantidad > 1:
        return f"{cantidad} municipios productores"
    return "0 municipios (destino alternativo disponible)"


def _traza_linea_ruta(fila: pd.Series, color: str, grosor: float, prefijo: str = "") -> go.Scattermap:
    """Construye una traza lineal OSRM entre un municipio productor y un comprador."""
    return go.Scattermap(
        lat=[fila["lat_productor"], fila["lat_comprador"]],
        lon=[fila["lon_productor"], fila["lon_comprador"]],
        mode="lines",
        line={"width": grosor, "color": color},
        showlegend=False,
        hoverinfo="text",
        text=(
            f"<b>{prefijo}{fila['nodo_productor']} → {fila['comprador_ancla']}</b><br>"
            f"Distancia OSRM: {float(fila['distancia_vial_km']):.1f} km<br>"
            f"Tiempo estimado: {float(fila['tiempo_traslado_min']):.0f} min<br>"
            f"Flete estimado: ${float(fila['costo_flete_mxn_kg']):.2f} MXN/kg"
        ),
    )


def _agregar_trazas_rutas(
    fig: go.Figure,
    df_rutas: pd.DataFrame,
    municipio_activo: str | None,
    comprador_activo: str | None,
) -> None:
    """Traza las 10 rutas óptimas OSRM y resalta la ruta activa si corresponde."""
    rutas_opt = df_rutas[df_rutas["es_ruta_optima"].astype(bool)]
    hay_activa = bool(municipio_activo and comprador_activo)

    for _, fila in rutas_opt.iterrows():
        es_la_activa = hay_activa and (
            fila["nodo_productor"] == municipio_activo
            and fila["comprador_ancla"] == comprador_activo
        )
        color = "rgba(27, 67, 50, 0.30)" if (hay_activa and not es_la_activa) else "#1B4332"
        grosor = 3.8 if es_la_activa else (1.8 if hay_activa else 2.8)
        fig.add_trace(_traza_linea_ruta(fila, color, grosor))

    if hay_activa:
        sel = df_rutas[
            (df_rutas["nodo_productor"] == municipio_activo)
            & (df_rutas["comprador_ancla"] == comprador_activo)
        ]
        if not sel.empty and not bool(sel.iloc[0]["es_ruta_optima"]):
            fig.add_trace(_traza_linea_ruta(sel.iloc[0], "#1B4332", 3.8, "Ruta elegida: "))


def _agregar_trazas_municipios(fig: go.Figure, df_rutas: pd.DataFrame) -> None:
    """Agrega los 10 municipios productores con etiquetas separadas y hover en español."""
    rutas_opt = df_rutas[df_rutas["es_ruta_optima"].astype(bool)]
    base = (rutas_opt if not rutas_opt.empty else df_rutas).drop_duplicates("nodo_productor").copy()
    base["pos_txt"] = base["nodo_productor"].map(
        lambda m: POSICIONES_ETIQUETA_MUNICIPIO.get(str(m), "top right")
    )
    for indice, (pos_txt, sub) in enumerate(base.groupby("pos_txt", sort=False)):
        datos = [
            [
                str(r["nodo_productor"]),
                str(r["comprador_ancla"]),
                float(r["distancia_vial_km"]),
                float(r["tiempo_traslado_min"]),
                float(r["costo_flete_mxn_kg"]),
            ]
            for _, r in sub.iterrows()
        ]
        fig.add_trace(
            go.Scattermap(
                lat=sub["lat_productor"].tolist(),
                lon=sub["lon_productor"].tolist(),
                mode="markers+text",
                marker={"size": 12, "color": "#1B4332"},
                text=sub["nodo_productor"].tolist(),
                textposition=str(pos_txt),
                textfont={"size": 11, "color": "#162920", "family": "Plus Jakarta Sans, sans-serif"},
                name="10 Municipios Productores",
                legendgroup="municipios",
                showlegend=(indice == 0),
                customdata=datos,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Comprador óptimo: <b>%{customdata[1]}</b><br>"
                    "Distancia por carretera (OSRM): <b>%{customdata[2]:.1f} km</b><br>"
                    "Tiempo estimado de viaje: <b>%{customdata[3]:.0f} min</b><br>"
                    "Costo estimado de flete: <b>$%{customdata[4]:.2f} MXN/kg</b><extra></extra>"
                ),
            )
        )


def _agregar_traza_compradores(fig: go.Figure, df_rutas: pd.DataFrame) -> None:
    """Agrega los 6 compradores formales sin texto fijo encima y con hover claro."""
    rutas_opt = df_rutas[df_rutas["es_ruta_optima"].astype(bool)]
    conteo_opt = rutas_opt["comprador_ancla"].value_counts().to_dict()
    comps = df_rutas.drop_duplicates("comprador_ancla").copy()
    datos = [
        [
            str(r["comprador_ancla"]),
            str(r["municipio_destino"]),
            _texto_municipios_asignados(int(conteo_opt.get(str(r["comprador_ancla"]), 0))),
        ]
        for _, r in comps.iterrows()
    ]
    fig.add_trace(
        go.Scattermap(
            lat=comps["lat_comprador"].tolist(),
            lon=comps["lon_comprador"].tolist(),
            mode="markers",
            marker={"size": 14, "color": "#B42318"},
            name="6 Compradores Formales",
            customdata=datos,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Municipio: %{customdata[1]}<br>"
                "Destino más cercano para: <b>%{customdata[2]}</b><extra></extra>"
            ),
        )
    )


def construir_mapa_red_logistica_colima(
    df_rutas: pd.DataFrame,
    municipio_activo: str | None = None,
    comprador_activo: str | None = None,
    altura: int = 500,
) -> go.Figure:
    """Construye la figura interactiva Plotly CARTO Positron para el Estado de Colima."""
    fig = go.Figure()
    _agregar_trazas_rutas(fig, df_rutas, municipio_activo, comprador_activo)
    _agregar_trazas_municipios(fig, df_rutas)
    _agregar_traza_compradores(fig, df_rutas)
    fig.update_layout(
        map={"style": "carto-positron", "center": {"lat": 19.14, "lon": -103.93}, "zoom": 8.65},
        height=altura,
        margin={"l": 4, "r": 4, "t": 38, "b": 4},
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Plus Jakarta Sans, sans-serif", "size": 12, "color": "#162920"},
        hoverlabel={
            "bgcolor": "#FFFFFF",
            "bordercolor": "#CBD8CF",
            "font": {"family": "Plus Jakarta Sans, sans-serif", "size": 12, "color": "#162920"},
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1.0,
            "bgcolor": "rgba(255, 255, 255, 0.92)",
            "font": {"size": 12, "color": "#162920"},
        },
    )
    return fig


def renderizar_tarjeta_mapa_colima(
    df_rutas: pd.DataFrame,
    titulo: str,
    subtitulo: str = SUBTITULO_MAPA_ESTATAL,
    municipio_activo: str | None = None,
    comprador_activo: str | None = None,
    altura: int = 500,
    clave_chart: str = "mapa_colima",
) -> None:
    """Renderiza el mapa interactivo dentro del contenedor blanco redondeado de AgroPulse."""
    fig = construir_mapa_red_logistica_colima(
        df_rutas,
        municipio_activo=municipio_activo,
        comprador_activo=comprador_activo,
        altura=altura,
    )
    with st.container(border=True):
        st.markdown(
            f'<div style="padding:2px 4px 6px 4px;">'
            f'<div style="font-size:1.06rem;font-weight:800;color:#163327;line-height:1.25;">{titulo}</div>'
            f'<div style="font-size:0.86rem;color:#2F483B;margin-top:3px;line-height:1.4;">{subtitulo}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            fig,
            width="stretch",
            key=clave_chart,
            config={
                "scrollZoom": True,
                "displaylogo": False,
                "modeBarButtonsToRemove": ["lasso2d", "select2d"],
            },
        )
