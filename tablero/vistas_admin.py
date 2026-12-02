"""Panel Admin / Negocio de AgroPulse Colima (Control de Margenes y Rutas).

Dashboard ejecutivo con simulador de comisiones, 4 KPIs vectoriales, veredicto
de salud financiera y 3 pestanas operativas reutilizando el mapa CARTO Positron.
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    ARCHIVO_PRECIOS_DIARIO,
    COMISION_BROKERAGE_PCT,
    COMPRADORES_ANCLA_COLIMA,
    DESCUENTO_COYOTE_PCT,
    NODOS_PRODUCTORES_COLIMA,
)
from pipeline.motor_brokerage import (
    estimar_merma_transporte_pct,
    seleccionar_vehiculo_optimo,
)
from tablero.componentes_admin import (
    aplicar_estilo_plotly,
    renderizar_encabezado_seccion,
    renderizar_kpi_admin,
    renderizar_topbar_workspace,
    renderizar_veredicto_ejecutivo,
)
from tablero.mapa_interactivo import (
    SUBTITULO_MAPA_ESTATAL,
    renderizar_tarjeta_mapa_colima,
)

OFERTAS_BASE_ADMIN: list[dict[str, str | float]] = [
    {"id_oferta": "Don Jose (Tecoman)", "municipio": "Tecomán", "calidad": "Primera", "kilos_ofrecidos": 180.0},
    {"id_oferta": "Dona Maria (Coquimatlan)", "municipio": "Coquimatlán", "calidad": "Primera", "kilos_ofrecidos": 60.0},
    {"id_oferta": "Huerta El Palmar (Armeria)", "municipio": "Armería", "calidad": "Extra", "kilos_ofrecidos": 300.0},
    {"id_oferta": "Don Ramiro (Ixtlahuacan)", "municipio": "Ixtlahuacán", "calidad": "Primera", "kilos_ofrecidos": 120.0},
    {"id_oferta": "Parcela San Antonio (Comala)", "municipio": "Comala", "calidad": "Extra", "kilos_ofrecidos": 220.0},
]


def obtener_parametros_negocio_activos() -> dict[str, str | float]:
    """Devuelve los parametros de comision y margen logistico vigentes en sesion."""
    return {
        "modo_comision": str(st.session_state.get("adm_modo_comision", "Porcentaje (%)")),
        "comision_pct": float(st.session_state.get("adm_comision_pct", COMISION_BROKERAGE_PCT)),
        "cuota_fija_kg": float(st.session_state.get("adm_cuota_fija_kg", 1.80)),
        "margen_flete_pct": float(st.session_state.get("adm_margen_flete_pct", 0.0)),
        "viajes_mes": int(st.session_state.get("adm_viajes_mes", 16)),
    }


def _precio_plaza_colima_admin(df_oro: pd.DataFrame, cultivo: str) -> float:
    """Obtiene la cotizacion mas reciente en Colima para calculos administrativos."""
    if ARCHIVO_PRECIOS_DIARIO.exists():
        df_d = pd.read_csv(ARCHIVO_PRECIOS_DIARIO)
        sub = df_d[(df_d["cultivo"] == cultivo) & (df_d["central_abasto"] == "Colima")]
        if not sub.empty:
            return float(sub.sort_values("fecha").iloc[-1]["precio_mayorista_mxn_kg"])
    sub_m = df_oro[(df_oro["cultivo"] == cultivo) & (df_oro["central_abasto"] == "Colima")]
    return float(sub_m.sort_values("periodo_mensual").iloc[-1]["precio_mayorista_mxn_kg"])


def simular_liquidacion_operador(
    ofertas: list[dict[str, str | float]],
    precio_plaza_kg: float,
    prima_comprador_pct: float,
    demanda_comprador_kg: float,
    rutas_comprador: pd.DataFrame,
    temp_max_c: float = 31.0,
    params: dict[str, str | float] | None = None,
) -> tuple[pd.DataFrame, dict[str, str | float | bool]]:
    """Liquida un camion aplicando comision y margen logistico configurables."""
    cfg = params or obtener_parametros_negocio_activos()
    df_of = pd.DataFrame(ofertas)
    peso_bruto = float(df_of["kilos_ofrecidos"].sum())
    peso_aceptado = min(peso_bruto, demanda_comprador_kg)
    df_of["kilos_asignados"] = (df_of["kilos_ofrecidos"] * (peso_aceptado / max(peso_bruto, 1.0))).round(1)

    mapa_d = dict(zip(rutas_comprador["nodo_productor"], rutas_comprador["distancia_vial_km"], strict=False))
    df_of["distancia_km"] = df_of["municipio"].map(mapa_d).fillna(30.0)
    dist_circuito = round(float(df_of["distancia_km"].max()) + 6.5 * max(0, len(df_of) - 1), 2)

    unidad = seleccionar_vehiculo_optimo(peso_aceptado)
    flete_real_total = round(
        float(unidad["maniobra_fija_mxn"]) + dist_circuito * float(unidad["tarifa_km_mxn"]), 2
    )
    factor_flete = 1.0 + float(cfg["margen_flete_pct"]) / 100.0
    flete_cobrado_kg = round((flete_real_total * factor_flete) / max(peso_aceptado, 1.0), 2)
    flete_recuperado_total = round(flete_cobrado_kg * peso_aceptado, 2)
    balance_flete_mxn = round(flete_recuperado_total - flete_real_total, 2)

    merma_pct = estimar_merma_transporte_pct(dist_circuito, temp_max_c, bool(unidad["refrigerado"]))
    precio_b2b = round(precio_plaza_kg * (1.0 + prima_comprador_pct / 100.0), 2)
    ingreso_ef_kg = round(precio_b2b * (1.0 - merma_pct / 100.0), 2)

    if str(cfg["modo_comision"]).startswith("Cuota"):
        comision_kg = round(float(cfg["cuota_fija_kg"]), 2)
    else:
        comision_kg = round(ingreso_ef_kg * (float(cfg["comision_pct"]) / 100.0), 2)

    pago_prod_kg = round(ingreso_ef_kg - flete_cobrado_kg - comision_kg, 2)
    pago_coyote_kg = round(precio_plaza_kg * (1.0 - DESCUENTO_COYOTE_PCT / 100.0), 2)
    comision_bruta_lote = round(comision_kg * peso_aceptado, 2)
    ganancia_neta_agropulse = round(comision_bruta_lote + balance_flete_mxn, 2)
    venta_efectiva_lote = round(ingreso_ef_kg * peso_aceptado, 2)

    df_of["pago_coyote_total_mxn"] = (df_of["kilos_asignados"] * pago_coyote_kg).round(2)
    df_of["pago_agropulse_total_mxn"] = (df_of["kilos_asignados"] * pago_prod_kg).round(2)
    df_of["ganancia_extra_productor_mxn"] = (
        df_of["pago_agropulse_total_mxn"] - df_of["pago_coyote_total_mxn"]
    ).round(2)

    resumen: dict[str, str | float | bool] = {
        "peso_ofertado_kg": round(peso_bruto, 1),
        "peso_consolidado_kg": round(peso_aceptado, 1),
        "porcentaje_llenado_pedido": round((peso_aceptado / demanda_comprador_kg) * 100.0, 1),
        "vehiculo_asignado": str(unidad["vehiculo"]),
        "distancia_circuito_recoleccion_km": dist_circuito,
        "merma_estimada_pct": merma_pct,
        "flete_total_mxn": flete_real_total,
        "flete_recuperado_mxn": flete_recuperado_total,
        "balance_flete_mxn": balance_flete_mxn,
        "flete_unitario_mxn_kg": flete_cobrado_kg,
        "precio_venta_comprador_kg": precio_b2b,
        "ingreso_efectivo_kg": ingreso_ef_kg,
        "comision_unitaria_kg": comision_kg,
        "pago_neto_productor_kg": pago_prod_kg,
        "pago_coyote_referencia_kg": pago_coyote_kg,
        "venta_efectiva_lote_mxn": venta_efectiva_lote,
        "comision_neta_agropulse_lote_mxn": comision_bruta_lote,
        "ganancia_total_agropulse_mxn": ganancia_neta_agropulse,
        "margen_agropulse_pct": round((ganancia_neta_agropulse / max(venta_efectiva_lote, 1.0)) * 100.0, 2),
        "ventaja_productor_vs_coyote_pct": round(
            ((pago_prod_kg - pago_coyote_kg) / max(pago_coyote_kg, 1.0)) * 100.0, 1
        ),
        "es_rentable_vs_coyote": bool(pago_prod_kg > pago_coyote_kg),
    }
    return df_of, resumen


def _renderizar_simulador_comisiones(df_oro: pd.DataFrame) -> tuple[str, dict[str, str | float]]:
    """Dibuja el panel interactivo de control de comisiones y parametros operativos."""
    with st.container(border=True):
        st.markdown("**Simulador de Comisiones y Politica Operativa**")
        c1, c2, c3, c4 = st.columns([1.2, 1.3, 1.2, 1.1])
        cultivo_adm = c1.selectbox(
            "Cultivo de referencia",
            sorted(df_oro["cultivo"].unique()),
            key="adm_cultivo_ref",
        )
        modo = c2.radio(
            "Esquema de comision",
            ["Porcentaje (%)", "Cuota fija ($ MXN/kg)"],
            key="adm_modo_comision",
            horizontal=True,
        )
        if modo.startswith("Cuota"):
            c3.slider(
                "Cuota AgroPulse ($/kg)",
                min_value=0.50,
                max_value=6.00,
                value=float(st.session_state.get("adm_cuota_fija_kg", 1.80)),
                step=0.10,
                key="adm_cuota_fija_kg",
            )
        else:
            c3.slider(
                "Comision sobre venta (%)",
                min_value=2.0,
                max_value=18.0,
                value=float(st.session_state.get("adm_comision_pct", COMISION_BROKERAGE_PCT)),
                step=0.5,
                key="adm_comision_pct",
            )
        c4.slider(
            "Colchon operativo en flete (%)",
            min_value=-10.0,
            max_value=20.0,
            value=float(st.session_state.get("adm_margen_flete_pct", 0.0)),
            step=1.0,
            key="adm_margen_flete_pct",
        )

        b1, b2 = st.columns([2.4, 1.0])
        b1.slider(
            "Viajes consolidados proyectados al mes",
            min_value=4,
            max_value=60,
            value=int(st.session_state.get("adm_viajes_mes", 16)),
            step=2,
            key="adm_viajes_mes",
        )
        if b2.button("Restablecer valores base (8.5%)", width="stretch"):
            st.session_state["adm_modo_comision"] = "Porcentaje (%)"
            st.session_state["adm_comision_pct"] = COMISION_BROKERAGE_PCT
            st.session_state["adm_margen_flete_pct"] = 0.0
            st.rerun()

    return cultivo_adm, obtener_parametros_negocio_activos()


def _construir_tabla_operaciones_camion(
    ofertas_base: list[dict[str, str | float]],
    precio_colima: float,
    df_rutas: pd.DataFrame,
    params: dict[str, str | float],
) -> tuple[pd.DataFrame, list[dict[str, str | float | bool]]]:
    """Calcula el estado de resultados por camion hacia los 6 compradores formales."""
    filas: list[dict[str, str | float]] = []
    resumenes: list[dict[str, str | float | bool]] = []
    for tienda, info in COMPRADORES_ANCLA_COLIMA.items():
        rutas_t = df_rutas[df_rutas["comprador_ancla"] == tienda]
        _, res = simular_liquidacion_operador(
            ofertas_base,
            precio_colima,
            float(info["prima_comercial_pct"]),
            float(info["demanda_lote_kg"]),
            rutas_t,
            31.0,
            params,
        )
        resumenes.append(res)
        peso = float(res["peso_consolidado_kg"])
        filas.append(
            {
                "Comprador Formal": tienda,
                "Unidad": str(res["vehiculo_asignado"]).split(" (")[0],
                "Kilos": peso,
                "Rejas (20 kg)": round(peso / 20.0, 0),
                "Precio Tienda ($/kg)": float(res["precio_venta_comprador_kg"]),
                "Venta Neta": float(res["venta_efectiva_lote_mxn"]),
                "Pago Agricultor": round(float(res["pago_neto_productor_kg"]) * peso, 2),
                "Costo Flete": float(res["flete_total_mxn"]),
                "Recuperado Flete": float(res["flete_recuperado_mxn"]),
                "Ganancia AgroPulse": float(res["ganancia_total_agropulse_mxn"]),
                "Margen (%)": float(res["margen_agropulse_pct"]),
                "Ventaja vs Coyote (%)": float(res["ventaja_productor_vs_coyote_pct"]),
            }
        )
    df_op = pd.DataFrame(filas).sort_values("Ganancia AgroPulse", ascending=False)
    return df_op.reset_index(drop=True), resumenes


def _renderizar_kpis_y_salud(
    resumenes: list[dict[str, str | float | bool]], params: dict[str, str | float]
) -> None:
    """Muestra los 4 KPIs superiores y la franja ejecutiva de salud financiera."""
    n = len(resumenes)
    gan_viaje = sum(float(r["ganancia_total_agropulse_mxn"]) for r in resumenes) / n
    peso_viaje = sum(float(r["peso_consolidado_kg"]) for r in resumenes) / n
    venta_viaje = sum(float(r["venta_efectiva_lote_mxn"]) for r in resumenes) / n
    pago_prod_viaje = sum(
        float(r["pago_neto_productor_kg"]) * float(r["peso_consolidado_kg"]) for r in resumenes
    ) / n
    flete_real = sum(float(r["flete_total_mxn"]) for r in resumenes) / n
    flete_rec = sum(float(r["flete_recuperado_mxn"]) for r in resumenes) / n
    margen_pct = sum(float(r["margen_agropulse_pct"]) for r in resumenes) / n

    viajes = int(params["viajes_mes"])
    gan_mes = gan_viaje * viajes
    fact_mes = venta_viaje * viajes
    margen_kg = gan_viaje / max(peso_viaje, 1.0)
    ton_mes = (peso_viaje * viajes) / 1000.0
    rejas_mes = (peso_viaje * viajes) / 20.0
    balance_flete = flete_rec - flete_real
    cobertura_flete = (flete_rec / max(flete_real, 1.0)) * 100.0
    pct_productor = (pago_prod_viaje / max(venta_viaje, 1.0)) * 100.0
    acento_flete = "#1B4D3E" if balance_flete >= -1.0 else "#A62B2B"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        renderizar_kpi_admin(
            "Ganancia neta AgroPulse",
            f"${gan_viaje:,.0f} / viaje",
            f"${gan_mes:,.0f} MXN/mes ({viajes} viajes)",
            icono="wallet",
        )
    with k2:
        renderizar_kpi_admin(
            "Margen por kilo y reja",
            f"${margen_kg:.2f} / kg",
            f"${margen_kg * 20:.1f} MXN/reja",
            icono="trending",
            badge=f"{margen_pct:.2f}% neto",
        )
    with k3:
        renderizar_kpi_admin(
            "Volumen total movido",
            f"{rejas_mes:,.0f} rejas/mes",
            f"{ton_mes:.1f} toneladas ({peso_viaje:,.0f} kg/viaje)",
            icono="package",
        )
    with k4:
        signo = "+" if balance_flete >= 0 else ""
        renderizar_kpi_admin(
            "Costo vs. recuperado flete",
            f"{signo}${balance_flete:,.0f} / viaje",
            f"Real ${flete_real:,.0f} · Cobrado ${flete_rec:,.0f}",
            acento=acento_flete,
            icono="truck",
        )

    renderizar_veredicto_ejecutivo(
        "Resumen ejecutivo de salud financiera",
        f"Facturacion B2B mensual proyectada: <b>${fact_mes:,.0f} MXN</b> · "
        f"Transferencia directa al productor: <b>{pct_productor:.1f}%</b> del valor neto · "
        f"Cobertura logistica de flete: <b>{cobertura_flete:.1f}%</b> · "
        f"Utilidad libre para AgroPulse: <b>${gan_mes:,.0f} MXN/mes</b>.",
        acento=acento_flete,
    )


def _graficar_distribucion_compradores_plotly(df_op: pd.DataFrame) -> go.Figure:
    """Grafico apilado interactivo: Pago al Agricultor + Flete + Ganancia AgroPulse."""
    fig = go.Figure()
    tiendas = df_op["Comprador Formal"].str.replace(" Colima", "").str.replace(" Híper", "")
    fig.add_trace(
        go.Bar(
            name="Pago Agricultores",
            x=tiendas,
            y=df_op["Pago Agricultor"],
            marker_color="#1B4D3E",
            hovertemplate="%{x}<br>Pago Agricultor: <b>$%{y:,.0f} MXN</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Costo Flete",
            x=tiendas,
            y=df_op["Costo Flete"],
            marker_color="#8C9A91",
            hovertemplate="%{x}<br>Flete Camion: <b>$%{y:,.0f} MXN</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Ganancia AgroPulse",
            x=tiendas,
            y=df_op["Ganancia AgroPulse"],
            marker_color="#C97A10",
            hovertemplate="%{x}<br>Ganancia AgroPulse: <b>$%{y:,.0f} MXN</b><extra></extra>",
        )
    )
    fig.update_layout(barmode="stack")
    fig = aplicar_estilo_plotly(fig, altura=340, titulo="Distribucion de Ingreso por Camion ($ MXN)")
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    return fig


def _construir_resumen_fruta_y_municipio(
    df_oro: pd.DataFrame, df_rutas: pd.DataFrame, params: dict[str, str | float]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calcula tablas comparativas de rentabilidad por fruta y por municipio."""
    lote_ref = [{"id_oferta": "Lote Base", "municipio": "Tecomán", "calidad": "Primera", "kilos_ofrecidos": 1000.0}]
    rutas_w = df_rutas[df_rutas["comprador_ancla"] == "Walmart Colima"]
    filas_f: list[dict[str, str | float]] = []
    for cult in sorted(df_oro["cultivo"].unique()):
        p_col = _precio_plaza_colima_admin(df_oro, cult)
        _, res_c = simular_liquidacion_operador(lote_ref, p_col, 7.5, 1000.0, rutas_w, 31.0, params)
        gan_kg = float(res_c["ganancia_total_agropulse_mxn"]) / 1000.0
        filas_f.append(
            {
                "Fruta": cult,
                "Precio Plaza ($/kg)": round(p_col, 2),
                "Pago Agricultor ($/kg)": float(res_c["pago_neto_productor_kg"]),
                "Ganancia ($/kg)": round(gan_kg, 2),
                "Ganancia por Reja": round(gan_kg * 20.0, 1),
                "Ganancia / Ton": round(float(res_c["ganancia_total_agropulse_mxn"]), 0),
                "Ventaja vs Coyote (%)": float(res_c["ventaja_productor_vs_coyote_pct"]),
            }
        )

    filas_m: list[dict[str, str | float]] = []
    rutas_opt = df_rutas[df_rutas["es_ruta_optima"]].copy()
    for muni, info_m in NODOS_PRODUCTORES_COLIMA.items():
        cult_m = str(info_m["cultivo_principal"])
        p_col = _precio_plaza_colima_admin(df_oro, cult_m)
        r_opt = rutas_opt[rutas_opt["nodo_productor"] == muni]
        tienda_opt = str(r_opt.iloc[0]["comprador_ancla"]) if not r_opt.empty else "Walmart Colima"
        prima_t = float(COMPRADORES_ANCLA_COLIMA[tienda_opt]["prima_comercial_pct"])
        rutas_t = df_rutas[df_rutas["comprador_ancla"] == tienda_opt]
        lote_m = [{"id_oferta": muni, "municipio": muni, "calidad": "Primera", "kilos_ofrecidos": 1000.0}]
        _, res_m = simular_liquidacion_operador(lote_m, p_col, prima_t, 1000.0, rutas_t, 31.0, params)
        gan_m_kg = float(res_m["ganancia_total_agropulse_mxn"]) / 1000.0
        filas_m.append(
            {
                "Municipio": muni,
                "Cultivo Insignia": cult_m,
                "Destino Optimo": tienda_opt,
                "Distancia (km)": float(r_opt.iloc[0]["distancia_vial_km"]) if not r_opt.empty else 25.0,
                "Pago Agricultor ($/kg)": float(res_m["pago_neto_productor_kg"]),
                "Ganancia ($/kg)": round(gan_m_kg, 2),
                "Ganancia / Ton": round(float(res_m["ganancia_total_agropulse_mxn"]), 0),
            }
        )
    df_f = pd.DataFrame(filas_f).sort_values("Ganancia / Ton", ascending=False).reset_index(drop=True)
    df_m = pd.DataFrame(filas_m).sort_values("Ganancia / Ton", ascending=False).reset_index(drop=True)
    return df_f, df_m


def renderizar_panel_admin(
    df_oro: pd.DataFrame,
    df_rutas: pd.DataFrame,
    ofertas_activas: list[dict[str, str | float]],
) -> None:
    """Orquesta el Panel Admin / Negocio en 3 pestanas ejecutivas limpias."""
    fecha_ult = str(df_oro["periodo_mensual"].max())
    renderizar_topbar_workspace(
        "AgroPulse OS  /  Direccion Financiera",
        "Panel Admin / Negocio",
        fecha_ult,
        "Control de Margenes, Fletes y Rutas",
    )
    cultivo_ref, params = _renderizar_simulador_comisiones(df_oro)
    precio_colima = _precio_plaza_colima_admin(df_oro, cultivo_ref)

    df_op, resumenes = _construir_tabla_operaciones_camion(
        ofertas_activas or OFERTAS_BASE_ADMIN, precio_colima, df_rutas, params
    )
    _renderizar_kpis_y_salud(resumenes, params)

    ventaja_min = float(df_op["Ventaja vs Coyote (%)"].min())
    if ventaja_min < 20.0:
        st.warning(
            f"Alerta de competitividad: con esta comision la mejora minima frente al coyote baja a "
            f"+{ventaja_min:.1f}%. Se recomienda conservar al menos +25% a favor del agricultor."
        )

    df_f, df_m = _construir_resumen_fruta_y_municipio(df_oro, df_rutas, params)
    t_op, t_rent, t_mapa = st.tabs(
        [
            "Operaciones por Camion y Comprador",
            "Rentabilidad por Fruta y Municipio",
            "Mapa Logistico OSRM (Colima)",
        ]
    )

    with t_op:
        renderizar_encabezado_seccion(
            f"Reparto de valor por camion completo — {cultivo_ref}",
            "Muestra cuanto se lleva el productor, cuanto cuesta el flete y cuanto retiene AgroPulse en cada tienda.",
        )
        with st.container(border=True):
            st.plotly_chart(
                _graficar_distribucion_compradores_plotly(df_op),
                width="stretch",
                config={"displayModeBar": False},
            )
        renderizar_encabezado_seccion(
            f"Desglose financiero por operacion — {cultivo_ref}",
            "Detalle operativo por comprador formal con kilos consolidados, recuperacion de flete y mejora frente al coyote.",
        )
        st.dataframe(
            df_op,
            hide_index=True,
            width="stretch",
            column_config={
                "Kilos": st.column_config.NumberColumn(format="%,.0f kg"),
                "Rejas (20 kg)": st.column_config.NumberColumn(format="%.0f rejas"),
                "Precio Tienda ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
                "Venta Neta": st.column_config.NumberColumn(format="$%,.0f MXN"),
                "Pago Agricultor": st.column_config.NumberColumn(format="$%,.0f MXN"),
                "Costo Flete": st.column_config.NumberColumn(format="$%,.0f MXN"),
                "Recuperado Flete": st.column_config.NumberColumn(format="$%,.0f MXN"),
                "Ganancia AgroPulse": st.column_config.NumberColumn(format="$%,.0f MXN"),
                "Margen (%)": st.column_config.NumberColumn(format="%.2f%%"),
                "Ventaja vs Coyote (%)": st.column_config.NumberColumn(format="+%.1f%%"),
            },
        )

    with t_rent:
        renderizar_encabezado_seccion(
            "Comparativa de rentabilidad por cultivo y municipio",
            "Identifica que fruta y que zona de Colima generan mayor utilidad por tonelada consolidada.",
        )
        g1, g2 = st.columns([1.0, 1.1], gap="medium")
        with g1, st.container(border=True):
            fig_f = go.Figure(
                go.Bar(
                    x=df_f["Fruta"],
                    y=df_f["Ganancia / Ton"],
                    marker_color=["#1B4D3E", "#246A54", "#6E8B7E", "#C97A10"],
                    text=[f"${v:,.0f} MXN" for v in df_f["Ganancia / Ton"]],
                    textposition="outside",
                    hovertemplate="%{x}<br>Ganancia / Ton: <b>$%{y:,.0f} MXN</b><extra></extra>",
                )
            )
            fig_f = aplicar_estilo_plotly(fig_f, altura=325, titulo="Ganancia por Tonelada segun Fruta")
            fig_f.update_yaxes(
                range=[0, float(df_f["Ganancia / Ton"].max()) * 1.25],
                tickprefix="$",
                tickformat=",.0f",
            )
            st.plotly_chart(fig_f, width="stretch", config={"displayModeBar": False})
        with g2, st.container(border=True):
            df_m_ord = df_m.sort_values("Ganancia / Ton", ascending=True)
            fig_m = go.Figure(
                go.Bar(
                    y=df_m_ord["Municipio"],
                    x=df_m_ord["Ganancia / Ton"],
                    orientation="h",
                    marker_color="#1B4D3E",
                    text=[f"${v:,.0f}" for v in df_m_ord["Ganancia / Ton"]],
                    textposition="outside",
                    hovertemplate="%{y}<br>Ganancia / Ton: <b>$%{x:,.0f} MXN</b><extra></extra>",
                )
            )
            fig_m = aplicar_estilo_plotly(fig_m, altura=325, titulo="Rentabilidad por Municipio ($ MXN / Ton)")
            fig_m.update_xaxes(
                range=[0, float(df_m_ord["Ganancia / Ton"].max()) * 1.25],
                tickprefix="$",
                tickformat=",.0f",
            )
            st.plotly_chart(fig_m, width="stretch", config={"displayModeBar": False})

        c_izq, c_der = st.columns([1.0, 1.15], gap="medium")
        with c_izq:
            renderizar_encabezado_seccion(
                "Rentabilidad por fruta (lote 1 tonelada)",
                "Compara el pago al agricultor y la ganancia de AgroPulse por kilo, reja y tonelada.",
            )
            st.dataframe(
                df_f,
                hide_index=True,
                width="stretch",
                column_config={
                    "Precio Plaza ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
                    "Pago Agricultor ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
                    "Ganancia ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
                    "Ganancia por Reja": st.column_config.NumberColumn(format="$%,.1f MXN"),
                    "Ganancia / Ton": st.column_config.NumberColumn(format="$%,.0f MXN"),
                    "Ventaja vs Coyote (%)": st.column_config.NumberColumn(format="+%.1f%%"),
                },
            )
        with c_der:
            renderizar_encabezado_seccion(
                "Rentabilidad por municipio y ruta optima",
                "Cruza el cultivo insignia de cada municipio con su comprador mas cercano.",
            )
            st.dataframe(
                df_m,
                hide_index=True,
                width="stretch",
                column_config={
                    "Distancia (km)": st.column_config.NumberColumn(format="%.1f km"),
                    "Pago Agricultor ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
                    "Ganancia ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
                    "Ganancia / Ton": st.column_config.NumberColumn(format="$%,.0f MXN"),
                },
            )

    with t_mapa:
        renderizar_tarjeta_mapa_colima(
            df_rutas,
            titulo="Red Estatal: 10 Municipios × 6 Compradores en Colima",
            subtitulo=SUBTITULO_MAPA_ESTATAL,
            altura=500,
            clave_chart="mapa_admin_osrm",
        )
        df_opt_rutas = df_rutas[df_rutas["es_ruta_optima"]][
            [
                "nodo_productor",
                "comprador_ancla",
                "distancia_vial_km",
                "tiempo_traslado_min",
                "costo_flete_mxn_kg",
            ]
        ].sort_values("distancia_vial_km")
        df_opt_rutas.columns = [
            "Municipio Origen",
            "Comprador Optimo en Colima",
            "Distancia Carretera (km)",
            "Tiempo Estimado (min)",
            "Flete Base ($/kg)",
        ]
        renderizar_encabezado_seccion(
            "Las 10 rutas optimas municipales en Colima",
            "Distancia vial real, tiempo estimado de traslado y tarifa base prorrateada por kilogramo.",
        )
        st.dataframe(
            df_opt_rutas,
            hide_index=True,
            width="stretch",
            column_config={
                "Distancia Carretera (km)": st.column_config.NumberColumn(format="%.1f km"),
                "Tiempo Estimado (min)": st.column_config.NumberColumn(format="%.0f min"),
                "Flete Base ($/kg)": st.column_config.NumberColumn(format="$%,.2f MXN"),
            },
        )
