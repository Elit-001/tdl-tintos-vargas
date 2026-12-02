"""Pestaña 3: Valor para el Comprador y Destinos (Vista Comprador B2B — Etapa 6).

Muestra a supermercados y mercados locales de Colima por qué abastecerse directo
con pools AgroPulse reduce merma en anaquel, acorta tiempos y estabiliza abasto.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from config import (
    ARCHIVO_CLIMA_DIARIO,
    COMPRADORES_ANCLA_COLIMA,
)
from pipeline.inteligencia_cadena import (
    calcular_calendario_estacional,
    evaluar_proveedores_comprador_b2b,
    formatear_meses_espanol,
)
from tablero.estilos import (
    renderizar_aviso_estado,
    renderizar_tarjeta_kpi,
    renderizar_titulo_seccion,
)


def _graficar_ahorro_merma(df_prov: pd.DataFrame, comprador: str) -> plt.Figure:
    """Compara visualmente merma directa AgroPulse vs. cadena tradicional."""
    top6 = df_prov.head(6)
    y = np.arange(len(top6))
    h = 0.35
    fig, ax = plt.subplots(figsize=(9.4, 3.4), facecolor="#FFFFFF")
    ax.set_facecolor("#FAFBF9")
    ax.barh(
        y + h / 2,
        top6["Merma Cadena Tradicional (%)"],
        h,
        color="#C86D1F",
        alpha=0.82,
        label="Abasto tradicional con intermediarios",
    )
    ax.barh(
        y - h / 2,
        top6["Merma Directa AgroPulse (%)"],
        h,
        color="#2D6A4F",
        label="Trato directo desde huerta (AgroPulse)",
    )
    ax.set_yticks(y, top6["Municipio Proveedor"])
    ax.invert_yaxis()
    ax.set_xlabel("Pérdida estimada de peso y frescura (%)")
    ax.set_title(
        f"Reducción de Merma al Abastecer {comprador} desde Municipios Cercanos",
        fontsize=10.2,
        fontweight="bold",
        color="#163327",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.25)
    ax.legend(loc="lower right", fontsize=8.2)
    fig.tight_layout()
    return fig


def renderizar_vista_comprador(df_oro: pd.DataFrame, df_rutas: pd.DataFrame) -> None:
    """Renderiza el panel de abastecimiento fresco y planeación semanal para tiendas."""
    renderizar_titulo_seccion(
        "tienda",
        "Abastecimiento Fresco Directo para Supermercados y Mercados de Colima",
        " Evalúa tiempos reales de llegada por carretera, ahorro de fruta sana en anaquel y meses de abasto estable.",
    )
    c1, c2 = st.columns(2)
    comprador = c1.selectbox(
        "Selecciona sucursal o centro comprador en Colima:",
        list(COMPRADORES_ANCLA_COLIMA.keys()),
        index=1,
        key="b2b_comp",
    )
    cultivo = c2.selectbox(
        "Producto a abastecer en anaquel:",
        sorted(df_oro["cultivo"].unique()),
        key="b2b_cult",
    )

    df_clima_d = (
        pd.read_csv(ARCHIVO_CLIMA_DIARIO)
        if ARCHIVO_CLIMA_DIARIO.exists()
        else pd.DataFrame({"fecha": ["2026-11-26"], "zona_agricola": ["Colima"], "temperatura_max_c": [30.5]})
    )
    df_prov, res_b2b = evaluar_proveedores_comprador_b2b(df_rutas, df_clima_d, comprador)

    k1, k2, k3 = st.columns(3)
    with k1:
        renderizar_tarjeta_kpi(
            "camion",
            "Origen Más Rápido y Fresco",
            str(res_b2b["municipio_mas_fresco"]),
            f"Llegada directa en {res_b2b['tiempo_minimo_min']:.1f} minutos por carretera",
            "#2D6A4F",
        )
    with k2:
        renderizar_tarjeta_kpi(
            "hoja",
            "Fruta Sana Salvada por Pedido",
            f"+{res_b2b['kilos_fruta_salvados_por_pedido']:.0f} kg",
            f"Sobre pedido estándar de {res_b2b['demanda_pedido_kg']:,.0f} kg (merma mínima {res_b2b['merma_minima_pct']}%)",
            "#163327",
        )
    with k3:
        info_c = COMPRADORES_ANCLA_COLIMA[comprador]
        renderizar_tarjeta_kpi(
            "escudo",
            "Trazabilidad de Origen",
            "10 Municipios",
            f"Ubicación verificada en {info_c['municipio']} con precio oficial de referencia",
            "#C86D1F",
        )

    st.pyplot(_graficar_ahorro_merma(df_prov, comprador))

    renderizar_titulo_seccion(
        "camion",
        f"Ranking de los 10 Municipios Proveedores hacia {comprador}",
        "Ordenado del menor al mayor tiempo real de traslado en carretera para maximizar vida de anaquel.",
    )
    st.dataframe(df_prov, hide_index=True, width="stretch")

    st.divider()
    df_est, res_est = calcular_calendario_estacional(df_oro, cultivo, "Colima")
    meses_abundancia = formatear_meses_espanol(res_est["meses_riesgo"])
    meses_escasez = formatear_meses_espanol(res_est["ventana_dorada"])
    renderizar_aviso_estado(
        "optimo",
        f"Guía de compras semanales para {cultivo} en {comprador}",
        f"Mayor abundancia regional y mejores precios de compra en {meses_abundancia}. "
        f"En meses de menor oferta ({meses_escasez}), conviene asegurar entregas anticipadas con pools locales.",
    )
    df_cal_comp = df_est[
        ["mes_nombre", "precio_promedio_kg", "estabilidad_texto", "clasificacion_mes"]
    ].rename(columns={
        "mes_nombre": "Mes",
        "precio_promedio_kg": "Precio Referencia Colima ($/kg)",
        "estabilidad_texto": "Estabilidad de Abasto",
        "clasificacion_mes": "Temporada Comercial",
    })
    st.dataframe(df_cal_comp, hide_index=True, width="stretch")
