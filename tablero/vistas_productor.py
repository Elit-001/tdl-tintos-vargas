"""Pestaña 2: Vender Mejor y Acopio Compartido (Vista Productor — Etapas 3, 4 y 5).

Incorpora barra de capacidad acoplada a la unidad vehicular asignada, cálculo real
de ahorro en flete con vecinos del mismo corredor cercano y Hoja de Trato SHA-256.
"""

import pandas as pd
import streamlit as st

from config import (
    ARCHIVO_CLIMA_DIARIO,
    ARCHIVO_PRECIOS_DIARIO,
    COMISION_BROKERAGE_PCT,
    COMPRADORES_ANCLA_COLIMA,
    FLETE_NACIONAL_DESDE_COLIMA_MXN_KG,
    NODOS_PRODUCTORES_COLIMA,
)
from pipeline.inteligencia_cadena import construir_hoja_trato_transparente
from pipeline.motor_brokerage import (
    liquidar_pool_multiproductor,
    seleccionar_vehiculo_optimo,
)
from tablero.estilos import (
    renderizar_aviso_estado,
    renderizar_tarjeta_kpi,
    renderizar_titulo_seccion,
)
from tablero.mapa_interactivo import (
    SUBTITULO_MAPA_ESTATAL,
    renderizar_tarjeta_mapa_colima,
)

KILAJES_VECINOS_BASE: tuple[tuple[float, str], ...] = (
    (180.0, "Primera"),
    (140.0, "Primera"),
    (260.0, "Extra"),
    (220.0, "Extra"),
)


def obtener_cotizacion_actual_plaza(
    df_oro: pd.DataFrame, cultivo: str, central: str = "Colima"
) -> tuple[float, str]:
    """Obtiene el precio oficial más reciente del SNIIM y la fecha exacta del reporte."""
    if ARCHIVO_PRECIOS_DIARIO.exists():
        df_d = pd.read_csv(ARCHIVO_PRECIOS_DIARIO)
        sub_d = df_d[(df_d["cultivo"] == cultivo) & (df_d["central_abasto"] == central)]
        if not sub_d.empty:
            fila = sub_d.sort_values("fecha").iloc[-1]
            return float(fila["precio_mayorista_mxn_kg"]), str(fila["fecha"])
    sub_m = df_oro[(df_oro["cultivo"] == cultivo) & (df_oro["central_abasto"] == central)]
    fila_m = sub_m.sort_values("periodo_mensual").iloc[-1]
    return float(fila_m["precio_mayorista_mxn_kg"]), str(fila_m["periodo_mensual"])


def obtener_clima_reciente_municipio(
    df_oro: pd.DataFrame, municipio: str
) -> tuple[float, float, str]:
    """Devuelve temperatura máxima, lluvia reciente y fecha para el municipio."""
    if ARCHIVO_CLIMA_DIARIO.exists():
        df_c = pd.read_csv(ARCHIVO_CLIMA_DIARIO)
        sub_c = df_c[df_c["zona_agricola"] == municipio]
        if not sub_c.empty:
            fila = sub_c.sort_values("fecha").iloc[-1]
            return (
                float(fila["temperatura_max_c"]),
                float(fila["precipitacion_acumulada_mm"]),
                str(fila["fecha"]),
            )
    fila_o = df_oro.iloc[-1]
    return float(fila_o["temperatura_max_c"]), 0.0, str(fila_o["periodo_mensual"])


def generar_semaforo_cosecha(
    precio_hoy: float, precio_mes_sig: float, temp_c: float, lluvia_mm: float, muni: str
) -> tuple[str, str, str]:
    """Traduce pronóstico y clima municipal a una recomendación clara sin emojis."""
    cambio_pct = ((precio_mes_sig - precio_hoy) / max(precio_hoy, 1.0)) * 100.0
    if cambio_pct >= 7.0:
        titulo = "CONSEJO: Si tu fruta aún aguanta en árbol, conviene esperar un poco"
        detalle = (
            f"Hoy se paga alrededor de ${precio_hoy:.2f}/kg en Colima, pero se estima que "
            f"suba cerca de ${precio_mes_sig:.2f}/kg el próximo mes (+{cambio_pct:.0f}%)."
        )
        tipo = "warning"
    elif cambio_pct <= -5.0:
        titulo = "CONSEJO: Conviene cortar y vender hoy mismo en grupo"
        detalle = (
            f"Hoy el precio está firme (${precio_hoy:.2f}/kg) y suele bajar el próximo mes "
            f"(hacia ${precio_mes_sig:.2f}/kg). Asegura tu venta en este corte."
        )
        tipo = "success"
    else:
        titulo = "CONSEJO: Buen momento para vender juntando carga con tus vecinos"
        detalle = (
            f"El precio se mantiene estable (${precio_hoy:.2f}/kg). Tu mayor ganancia hoy "
            "está en compartir camión para no entregar tu cosecha barata al coyote."
        )
        tipo = "success"
    aviso_clima = (
        f"En {muni} se registran {temp_c:.1f} °C: embarca temprano para evitar pérdida de peso por calor."
        if temp_c >= 30.5
        else f"Clima favorable en {muni} ({temp_c:.1f} °C y {lluvia_mm:.1f} mm de lluvia): traslado fresco."
    )
    return tipo, titulo, f"{detalle} {aviso_clima}"


def _construir_vecinos_corredor(
    rutas_sub: pd.DataFrame, municipio: str, num_vecinos: int
) -> list[dict[str, str | float]]:
    """Genera vecinos del mismo municipio o corredor cercano para una ruta realista."""
    if num_vecinos <= 0:
        return []
    fila_mia = rutas_sub[rutas_sub["nodo_productor"] == municipio].iloc[0]
    dist_mia = float(fila_mia["distancia_vial_km"])
    cercanos = (
        rutas_sub.assign(dif=(rutas_sub["distancia_vial_km"] - dist_mia).abs())
        .sort_values("dif")["nodo_productor"]
        .tolist()
    )
    corredor = [municipio, *cercanos[:3]]
    return [
        {
            "id_oferta": f"Vecino {i + 1}",
            "municipio": corredor[i % len(corredor)],
            "calidad": KILAJES_VECINOS_BASE[i][1],
            "kilos_ofrecidos": KILAJES_VECINOS_BASE[i][0],
        }
        for i in range(num_vecinos)
    ]


def _renderizar_tarjetas_liquidacion(
    kilos_mios: float,
    res: dict[str, str | float | bool],
    flete_solo_kg: float,
    comprador: str,
    fecha_sniim: str,
) -> None:
    """Muestra dinero libre, referencia coyote y ahorro real de flete sin ceros falsos."""
    pago_kg = float(res["pago_neto_productor_kg"])
    coyote_kg = float(res["pago_coyote_referencia_kg"])
    flete_pool_kg = float(res["flete_unitario_mxn_kg"])
    mi_libre = round(kilos_mios * pago_kg, 2)
    mi_coyote = round(kilos_mios * coyote_kg, 2)
    mi_extra = round(mi_libre - mi_coyote, 2)
    ahorro_kg = round(flete_solo_kg - flete_pool_kg, 2)
    ahorro_lote = round(max(0.0, flete_solo_kg - flete_pool_kg) * kilos_mios, 0)

    if ahorro_kg >= 0.05:
        txt_flete = f"Ahorras ${ahorro_kg:.2f}/kg en flete (${ahorro_lote:,.0f} MXN en tu lote)"
    else:
        txt_flete = f"Flete compartido hacia {comprador}: ${flete_pool_kg:.2f}/kg"

    c1, c2, c3 = st.columns(3)
    with c1:
        renderizar_tarjeta_kpi(
            "dinero",
            "Dinero libre en tu mano con AgroPulse",
            f"${mi_libre:,.0f} MXN",
            f"${pago_kg:.2f}/kg libres · {kilos_mios/20.0:.1f} rejas de 20 kg · SNIIM {fecha_sniim}",
            "#2D6A4F",
        )
    with c2:
        renderizar_tarjeta_kpi(
            "alerta",
            "Lo que te pagaría el coyote (-38%)",
            f"${mi_coyote:,.0f} MXN",
            f"Aprox. ${coyote_kg:.2f}/kg a pie de huerta sin contrato formal",
            "#B42318",
        )
    with c3:
        renderizar_tarjeta_kpi(
            "camion",
            "Dinero extra que rescatas hoy",
            f"+${mi_extra:,.0f} MXN",
            txt_flete,
            "#163327",
        )


def _renderizar_comparador_plazas_y_hoja_trato(
    df_oro: pd.DataFrame,
    df_rutas: pd.DataFrame,
    df_liq: pd.DataFrame,
    res: dict[str, str | float | bool],
    cultivo: str,
    municipio: str,
    comprador: str,
    fecha_sniim: str,
) -> None:
    """Muestra mapa interactivo de ruta, comparador nacional y la Hoja de Trato Transparente."""
    sel = df_rutas[
        (df_rutas["nodo_productor"] == municipio)
        & (df_rutas["comprador_ancla"] == comprador)
    ].iloc[0]
    col_mapa, col_comp = st.columns([1.2, 1.0])
    with col_mapa:
        renderizar_tarjeta_mapa_colima(
            df_rutas,
            titulo=(
                f"Ruta Carretera Activa: {municipio} hacia {comprador} "
                f"({sel['distancia_vial_km']} km · {sel['tiempo_traslado_min']} min)"
            ),
            subtitulo=SUBTITULO_MAPA_ESTATAL,
            municipio_activo=municipio,
            comprador_activo=comprador,
            altura=440,
            clave_chart="mapa_ruta_productor",
        )
    with col_comp:
        filas_p: list[dict[str, str | float]] = []
        for plaza, flete_nac in FLETE_NACIONAL_DESDE_COLIMA_MXN_KG.items():
            p_plaza, f_rep = obtener_cotizacion_actual_plaza(df_oro, cultivo, plaza)
            filas_p.append({
                "Destino": plaza,
                "Precio oficial ($/kg)": round(p_plaza, 2),
                "Traslado est. ($/kg)": round(flete_nac, 2),
                "Libre aprox. ($/kg)": round(p_plaza - flete_nac, 2),
                "Boletín": f_rep,
            })
        df_plazas = pd.DataFrame(filas_p).sort_values("Libre aprox. ($/kg)", ascending=False)
        mejor = str(df_plazas.iloc[0]["Destino"])
        renderizar_aviso_estado(
            "optimo",
            f"Mejor destino mayorista hoy: {mejor}",
            "Comparación descontando costo estimado de traslado desde Colima.",
        )
        st.dataframe(df_plazas, hide_index=True, width="stretch")

    st.divider()
    renderizar_titulo_seccion(
        "trato",
        "Hoja de Trato Transparente (Lista para Compartir con Vecinos)",
        f"Desglose verificable con cuota fija de {COMISION_BROKERAGE_PCT}% solo al concretar la venta y sello oficial de datos.",
    )
    sha_lote = str(df_oro["linaje_sha256_bronce"].iloc[0])
    texto_trato, df_csv_trato = construir_hoja_trato_transparente(
        df_liq, res, cultivo, comprador, fecha_sniim, sha_lote
    )
    if st.button("Generar Hoja de Trato Transparente", type="primary"):
        st.session_state["mostrar_hoja_trato"] = True
    if st.session_state.get("mostrar_hoja_trato", False):
        st.code(texto_trato, language="text")
        d1, d2 = st.columns(2)
        d1.download_button(
            "Descargar Hoja de Trato para WhatsApp (.txt)",
            data=texto_trato.encode("utf-8"),
            file_name=f"trato_agropulse_{municipio.lower()}.txt",
            mime="text/plain",
        )
        d2.download_button(
            "Descargar Tabla de Liquidación (.csv)",
            data=df_csv_trato.to_csv(index=False, lineterminator="\n").encode("utf-8"),
            file_name=f"liquidacion_pool_{municipio.lower()}.csv",
            mime="text/csv",
        )


def renderizar_vista_productor_clara(
    df_oro: pd.DataFrame, df_rutas: pd.DataFrame, precio_pronosticado_colima: float
) -> None:
    """Renderiza la calculadora de venta justa y el simulador de Pool Vecinal."""
    if "vecinos_extra_pool" not in st.session_state:
        st.session_state["vecinos_extra_pool"] = []

    renderizar_titulo_seccion(
        "dinero",
        "Calculadora de Venta Justa y Acopio Compartido en Rejas o Kilos",
        "Consulta cuánto recibes libre en tu mano hoy y cómo baja el flete al compartir camión con productores vecinos.",
    )
    p1, p2, p3, p4 = st.columns([1.3, 1.3, 1.2, 1.3])
    cultivo = p1.selectbox(
        "1. ¿Qué cosechaste?", sorted(df_oro["cultivo"].unique()), key="prod_cultivo"
    )
    municipio = p2.selectbox("2. Tu municipio en Colima:", list(NODOS_PRODUCTORES_COLIMA.keys()))
    modo_u = p3.radio("3. Unidad de conteo:", ["Rejas de 20 kg", "Kilos sueltos"])
    if modo_u == "Rejas de 20 kg":
        rejas = p4.number_input("Cantidad de rejas (20 kg):", min_value=1, max_value=250, value=10, step=1)
        kilos_mios = float(rejas * 20.0)
    else:
        kilos_mios = float(
            p4.number_input("Cantidad en kilos (kg):", min_value=15.0, max_value=5000.0, value=200.0, step=10.0)
        )

    s1, s2 = st.columns([1.4, 1.2])
    comprador = s1.selectbox(
        "Comprador formal destino en Colima:", list(COMPRADORES_ANCLA_COLIMA.keys()), index=1
    )
    num_vecinos = s2.slider(
        "Simulador de Pool Vecinal (¿cuántos vecinos cercanos se suman al camión?):",
        min_value=0,
        max_value=4,
        value=3,
    )

    precio_colima, fecha_sniim = obtener_cotizacion_actual_plaza(df_oro, cultivo, "Colima")
    temp_muni, lluvia_muni, _ = obtener_clima_reciente_municipio(df_oro, municipio)
    tipo_sem, tit_sem, txt_sem = generar_semaforo_cosecha(
        precio_colima, precio_pronosticado_colima, temp_muni, lluvia_muni, municipio
    )
    renderizar_aviso_estado(tipo_sem, tit_sem, txt_sem)

    info_comp = COMPRADORES_ANCLA_COLIMA[comprador]
    rutas_sub = df_rutas[df_rutas["comprador_ancla"] == comprador]
    mi_oferta = [{"id_oferta": "Tu Cosecha", "municipio": municipio, "calidad": "Primera", "kilos_ofrecidos": kilos_mios}]
    _, res_solo = liquidar_pool_multiproductor(
        mi_oferta, precio_colima, float(info_comp["prima_comercial_pct"]), float(info_comp["demanda_lote_kg"]), rutas_sub, temp_muni
    )
    vecinos_corredor = _construir_vecinos_corredor(rutas_sub, municipio, num_vecinos)
    ofertas_pool = [*vecinos_corredor, *st.session_state["vecinos_extra_pool"], *mi_oferta]
    df_liq, res = liquidar_pool_multiproductor(
        ofertas_pool, precio_colima, float(info_comp["prima_comercial_pct"]), float(info_comp["demanda_lote_kg"]), rutas_sub, temp_muni
    )

    _renderizar_tarjetas_liquidacion(
        kilos_mios, res, float(res_solo["flete_unitario_mxn_kg"]), comprador, fecha_sniim
    )
    if not bool(res["es_rentable_vs_coyote"]):
        renderizar_aviso_estado(
            "alerta",
            "Aviso de flete elevado por poco volumen",
            "Viajando con tan pocos kilos la camioneta absorbe mucha ganancia. Súmate con 1 o más vecinos en el control superior.",
        )

    peso_cons = float(res["peso_consolidado_kg"])
    unidad_real = seleccionar_vehiculo_optimo(peso_cons)
    cap_unidad = float(unidad_real["capacidad_max_kg"])
    pct_unidad = round((peso_cons / max(cap_unidad, 1.0)) * 100.0, 1)
    texto_prog = (
        f"Ocupación de unidad: {peso_cons:,.0f} de {cap_unidad:,.0f} kg ({pct_unidad}%) · "
        f"Unidad asignada: {res['vehiculo_asignado']} · Pedido tienda: {info_comp['demanda_lote_kg']:,.0f} kg"
    )
    st.progress(min(1.0, pct_unidad / 100.0), text=texto_prog)

    b1, b2 = st.columns(2)
    if b1.button("Sumar mi lote como vecino confirmado al viaje"):
        idx_n = len(st.session_state["vecinos_extra_pool"]) + 1
        st.session_state["vecinos_extra_pool"].append(
            {"id_oferta": f"Vecino Extra {idx_n}", "municipio": municipio, "calidad": "Primera", "kilos_ofrecidos": kilos_mios}
        )
        st.rerun()
    if b2.button("Restablecer simulación base"):
        st.session_state["vecinos_extra_pool"] = []
        st.rerun()

    df_tabla = pd.DataFrame({
        "Participante": df_liq["id_oferta"],
        "Municipio": df_liq["municipio"],
        "Kilos en el camión": df_liq["kilos_asignados"],
        "Equivalente en rejas (20 kg)": (df_liq["kilos_asignados"] / 20.0).round(1),
        "Distancia real (km)": df_liq["distancia_km"],
        "Con el coyote ($)": df_liq["pago_coyote_total_mxn"],
        "Libre con AgroPulse ($)": df_liq["pago_agropulse_total_mxn"],
        "Dinero extra rescatado ($)": df_liq["ganancia_extra_productor_mxn"],
    })
    st.dataframe(df_tabla, hide_index=True, width="stretch")
    st.divider()
    _renderizar_comparador_plazas_y_hoja_trato(
        df_oro, df_rutas, df_liq, res, cultivo, municipio, comprador, fecha_sniim
    )
