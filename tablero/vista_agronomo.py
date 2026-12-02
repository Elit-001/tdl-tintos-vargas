"""Pestaña 1: Planear Siembra y Cuidado en Campo (Vista Agrónomo — Etapas 1 y 2).

Presenta con datos reales y lenguaje natural de campo:
1. Gráfica explícita del precio promedio mensual y rango mínimo–máximo histórico.
2. Tarjetas KPI de altura uniforme con meses en orden natural del calendario.
3. Monitor climático de 7 días por municipio con 3 recomendaciones de manejo.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from config import (
    ARCHIVO_CLIMA_DIARIO,
    ARCHIVO_PRECIOS_DIARIO,
    NODOS_PRODUCTORES_COLIMA,
)
from pipeline.inteligencia_cadena import (
    calcular_calendario_estacional,
    comparar_rentabilidad_cultivos_municipio,
    evaluar_clima_agronomico_municipio,
    formatear_meses_espanol,
)
from tablero.estilos import (
    renderizar_aviso_estado,
    renderizar_tarjeta_kpi,
    renderizar_titulo_seccion,
)


def _graficar_ventana_estacional(
    df_mes: pd.DataFrame, cultivo: str, central: str
) -> plt.Figure:
    """Dibuja promedios mensuales y rangos min-max sin choques de etiquetas."""
    colores = {
        "Ventana Dorada": "#2D6A4F",
        "Temporada Regular": "#8AA395",
        "Riesgo por Sobreoferta": "#B42318",
    }
    c_barras = [colores.get(str(c), "#8AA395") for c in df_mes["clasificacion_mes"]]
    x = np.arange(len(df_mes))
    medias = df_mes["precio_promedio_kg"].to_numpy(dtype=float)
    maximos = df_mes["precio_maximo_kg"].to_numpy(dtype=float)
    err_inf = np.maximum(0.0, medias - df_mes["precio_minimo_kg"].to_numpy(dtype=float))
    err_sup = np.maximum(0.0, maximos - medias)

    fig, ax = plt.subplots(figsize=(10.2, 4.3), facecolor="#FFFFFF")
    ax.set_facecolor("#FAFBF9")
    barras = ax.bar(x, medias, color=c_barras, width=0.60, zorder=3)
    ax.errorbar(
        x, medias, yerr=[err_inf, err_sup], fmt="none", ecolor="#1B3328", capsize=4, lw=1.3, zorder=4
    )
    techo_y = float(maximos.max())
    margen_etq = max(0.8, techo_y * 0.032)
    for rect, val_m, val_max in zip(barras, medias, maximos, strict=False):
        ax.text(
            rect.get_x() + rect.get_width() / 2.0,
            val_max + margen_etq,
            f"${val_m:.1f}",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color="#162920",
        )
    ax.set_ylim(0, techo_y * 1.24)
    ax.set_xticks(x, [str(m)[:3] for m in df_mes["mes_nombre"]], fontweight="bold")
    ax.set_ylabel("Precio mayorista ($/kg)", color="#162920", fontweight="bold")
    fig.suptitle(
        f"Precio Promedio Mensual Histórico (2022–2026): {cultivo} en {central}",
        fontsize=11.2,
        fontweight="bold",
        color="#162920",
        y=0.98,
    )
    ax.set_title(
        "La barra muestra el promedio de cada mes en los últimos 4–5 años (SNIIM) y la línea vertical indica el rango mínimo–máximo registrado.",
        fontsize=8.6,
        color="#2F483B",
        pad=26,
    )
    leyenda = [
        Patch(facecolor="#2D6A4F", label="Verde bosque = Ventana Dorada (mejores precios)"),
        Patch(facecolor="#B42318", label="Terracota = Meses de sobreoferta"),
        Line2D([0], [0], color="#1B3328", lw=1.4, marker="|", markersize=7, label="Línea vertical = Rango mínimo a máximo histórico"),
    ]
    ax.legend(
        handles=leyenda,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.13),
        ncol=3,
        frameon=False,
        fontsize=8.0,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.25, zorder=0)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return fig


def _renderizar_bloque_estacional(
    df_oro: pd.DataFrame, cultivo: str, central: str
) -> None:
    """Renderiza tarjetas uniformes con meses ordenados y gráfica explícita."""
    df_mes, res_est = calcular_calendario_estacional(df_oro, cultivo, central)
    dorada_txt = formatear_meses_espanol(res_est["ventana_dorada"])
    riesgo_txt = formatear_meses_espanol(res_est["meses_riesgo"])
    siembra_txt = formatear_meses_espanol(res_est["meses_accion_campo"])

    k1, k2, k3 = st.columns(3)
    with k1:
        renderizar_tarjeta_kpi(
            "calendario",
            "Ventana Dorada de Venta",
            dorada_txt,
            f"Promedio máximo histórico hasta ${res_est['mejor_precio_historico_kg']:.2f}/kg",
            "#2D6A4F",
        )
    with k2:
        renderizar_tarjeta_kpi(
            "hoja",
            f"Cuándo programar {res_est['labor_recomendada']}",
            siembra_txt,
            f"Ciclo medio estimado de {res_est['duracion_ciclo_meses']} meses en Colima",
            "#163327",
        )
    with k3:
        renderizar_tarjeta_kpi(
            "alerta",
            "Meses de Mayor Sobreoferta",
            riesgo_txt,
            f"Promedio mínimo cercano a ${res_est['piso_historico_kg']:.2f}/kg",
            "#B42318",
        )

    st.pyplot(_graficar_ventana_estacional(df_mes, cultivo, central))
    renderizar_aviso_estado(
        "optimo",
        f"Plan de manejo sugerido para {cultivo}",
        f"En los registros oficiales de {central}, los mejores precios se concentran en {dorada_txt} "
        f"(barras verde bosque). Programa tu {res_est['labor_recomendada']} en {siembra_txt} "
        f"y evita concentrar cortes fuertes durante {riesgo_txt} (barras terracota).",
    )


def _renderizar_monitor_climatico(municipio: str) -> None:
    """Muestra las condiciones reales de 7 días y 3 recomendaciones agronómicas."""
    renderizar_titulo_seccion(
        "termometro",
        f"Monitor Climático de 7 Días en {municipio}",
        "Cálculo directo sobre estaciones satelitales Open-Meteo para cuidar riego, corte y sanidad.",
    )
    if not ARCHIVO_CLIMA_DIARIO.exists():
        return
    df_clima_d = pd.read_csv(ARCHIVO_CLIMA_DIARIO)
    diag = evaluar_clima_agronomico_municipio(df_clima_d, municipio)

    c1, c2, c3 = st.columns(3)
    with c1:
        renderizar_tarjeta_kpi(
            "termometro",
            "Temperatura Máxima (7 días)",
            f"{diag['temp_max_7d_c']:.1f} °C",
            f"Promedio diario: {diag['temp_media_7d_c']:.1f} °C · Corte {diag['fecha_corte']}",
            "#C86D1F",
        )
    with c2:
        renderizar_tarjeta_kpi(
            "calendario",
            "Lluvia Acumulada (7 días)",
            f"{diag['lluvia_acumulada_7d_mm']:.1f} mm",
            f"Humedad media del aire: {diag['humedad_media_7d_pct']:.0f}%",
            "#2D6A4F",
        )
    with c3:
        renderizar_tarjeta_kpi(
            "hoja",
            "Agua Evaporada por el Cultivo",
            f"{diag['evapotranspiracion_7d_mm']:.1f} mm",
            "Referencia acumulada de 7 días para reponer riego",
            "#163327",
        )

    for rec in diag["recomendaciones"]:
        renderizar_aviso_estado(rec["nivel"], rec["titulo"], rec["accion"])


def renderizar_vista_agronomo(df_oro: pd.DataFrame, df_rutas: pd.DataFrame) -> None:
    """Punto de entrada principal de la Pestaña 1 (Planeación de Siembra y Cuidado)."""
    renderizar_titulo_seccion(
        "calendario",
        "Calendario de Siembra, Floración y Ventana Dorada de Precios",
        "Descubre en qué meses vale más tu fruta según 4–5 años de registros reales y planea tus labores a tiempo.",
    )
    f1, f2, f3 = st.columns(3)
    municipio = f1.selectbox(
        "Municipio de tu parcela:", list(NODOS_PRODUCTORES_COLIMA.keys()), key="agro_muni"
    )
    cultivo = f2.selectbox(
        "Cultivo a planear:", sorted(df_oro["cultivo"].unique()), key="agro_cult"
    )
    mercados = sorted(df_oro["central_abasto"].unique())
    idx_col = mercados.index("Colima") if "Colima" in mercados else 0
    central = f3.selectbox("Plaza de venta objetivo:", mercados, index=idx_col, key="agro_plaza")

    _renderizar_bloque_estacional(df_oro, cultivo, central)
    st.divider()
    _renderizar_monitor_climatico(municipio)
    st.divider()

    renderizar_titulo_seccion(
        "hoja",
        f"Comparativa de Cultivos para Sembrar o Atender en {municipio}",
        "Resumen claro de precios actuales en Colima, costo de traslado local y mejores meses del año.",
    )
    df_prec_d = (
        pd.read_csv(ARCHIVO_PRECIOS_DIARIO)
        if ARCHIVO_PRECIOS_DIARIO.exists()
        else pd.DataFrame(columns=["fecha", "cultivo", "central_abasto", "precio_mayorista_mxn_kg"])
    )
    df_comp = comparar_rentabilidad_cultivos_municipio(
        df_oro, df_prec_d, df_rutas, municipio
    )
    st.dataframe(df_comp, hide_index=True, width="stretch")
