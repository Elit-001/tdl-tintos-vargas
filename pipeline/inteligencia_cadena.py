"""Motor Analítico de Cadena de Valor Completa ('De la Semilla al Anaquel').

Calcula con datos 100% reales de Capa Oro, Publicado y Bronce:
1. Ventanas Doradas de cosecha y riesgo estacional de sobreoferta (Etapa 1).
2. Reglas agronómicas climáticas de 7 días por municipio en Colima (Etapa 2).
3. Hoja de Trato Transparente con cuadre aritmético y sello SHA-256 (Etapas 3-5).
4. Ranking de frescura y ahorro de merma en anaquel por comprador B2B (Etapa 6).
"""

import pandas as pd

from config import (
    COMISION_BROKERAGE_PCT,
    COMPRADORES_ANCLA_COLIMA,
    DESCUENTO_COYOTE_PCT,
)
from pipeline.motor_brokerage import estimar_merma_transporte_pct

NOMBRES_MESES_ES: dict[int, str] = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}

CICLO_FENOLOGICO_COLIMA: dict[str, tuple[int, str]] = {
    "Limón Mexicano": (4, "poda e inducción floral"),
    "Papaya Maradol": (8, "trasplante en parcela"),
    "Plátano Chiapas": (9, "siembra o selección de hijuelo"),
    "Aguacate Hass": (7, "amarre de floración principal"),
}


def _clasificar_estabilidad_campo(variacion_pct: float) -> str:
    """Traduce la variación porcentual mensual a lenguaje claro sin tecnicismos."""
    if variacion_pct <= 9.0:
        return "Muy estable"
    if variacion_pct <= 15.0:
        return "Moderado"
    return "Cambiante"


def _ordenar_meses_calendario_natural(meses_num: list[int]) -> list[int]:
    """Ordena meses en secuencia cronológica natural (incluyendo cruce Dic-Ene)."""
    unicos = sorted(set(meses_num))
    if len(unicos) <= 1:
        return unicos
    if 1 in unicos and 12 in unicos:
        saltos = [
            ((unicos[(i + 1) % len(unicos)] - unicos[i]) % 12, i)
            for i in range(len(unicos))
        ]
        _, idx_mayor_salto = max(saltos, key=lambda x: x[0])
        inicio = (idx_mayor_salto + 1) % len(unicos)
        return unicos[inicio:] + unicos[:inicio]
    return unicos


def formatear_meses_espanol(meses: list[str]) -> str:
    """Une nombres de meses en español natural (ej. 'Junio, Julio y Agosto')."""
    if not meses:
        return ""
    if len(meses) == 1:
        return meses[0]
    return f"{', '.join(meses[:-1])} y {meses[-1]}"


def calcular_calendario_estacional(
    df_oro: pd.DataFrame, cultivo: str, central: str = "Colima"
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Calcula los 3 mejores meses de venta (Ventana Dorada) y meses de riesgo."""
    sub = df_oro[
        (df_oro["cultivo"] == cultivo) & (df_oro["central_abasto"] == central)
    ].copy()
    sub["mes_num"] = sub["periodo_mensual"].str.slice(5, 7).astype(int)
    res_mes = (
        sub.groupby("mes_num", as_index=False)
        .agg(
            precio_promedio_kg=("precio_mayorista_mxn_kg", "mean"),
            precio_minimo_kg=("precio_mayorista_mxn_kg", "min"),
            precio_maximo_kg=("precio_mayorista_mxn_kg", "max"),
            variacion_pct=("volatilidad_mensual_pct", "mean"),
        )
        .sort_values("mes_num")
        .reset_index(drop=True)
    )
    res_mes["mes_nombre"] = res_mes["mes_num"].map(NOMBRES_MESES_ES)
    top3_nums = _ordenar_meses_calendario_natural(
        res_mes.nlargest(3, "precio_promedio_kg")["mes_num"].tolist()
    )
    low3_nums = _ordenar_meses_calendario_natural(
        res_mes.nsmallest(3, "precio_promedio_kg")["mes_num"].tolist()
    )
    top3, low3 = set(top3_nums), set(low3_nums)

    res_mes["clasificacion_mes"] = [
        "Ventana Dorada"
        if m in top3
        else ("Riesgo por Sobreoferta" if m in low3 else "Temporada Regular")
        for m in res_mes["mes_num"]
    ]
    res_mes["estabilidad_texto"] = res_mes["variacion_pct"].apply(
        _clasificar_estabilidad_campo
    )
    meses_ciclo, labor = CICLO_FENOLOGICO_COLIMA.get(cultivo, (5, "siembra"))
    siembra_nums = _ordenar_meses_calendario_natural(
        [((int(m) - meses_ciclo - 1) % 12) + 1 for m in top3_nums]
    )
    resumen = {
        "ventana_dorada": [NOMBRES_MESES_ES[m] for m in top3_nums],
        "meses_riesgo": [NOMBRES_MESES_ES[m] for m in low3_nums],
        "mejor_precio_historico_kg": round(
            float(res_mes["precio_promedio_kg"].max()), 2
        ),
        "piso_historico_kg": round(float(res_mes["precio_promedio_kg"].min()), 2),
        "meses_accion_campo": [NOMBRES_MESES_ES[m] for m in siembra_nums],
        "labor_recomendada": labor,
        "duracion_ciclo_meses": meses_ciclo,
    }
    return res_mes.round(2), resumen


def _generar_reglas_agronomicas(
    temp_max: float, lluvia_mm: float, humedad_pct: float, et0_mm: float, muni: str
) -> list[dict[str, str]]:
    """Evalúa reglas agronómicas explícitas sobre datos reales del municipio."""
    reglas: list[dict[str, str]] = []
    if temp_max >= 33.5:
        reglas.append({
            "nivel": "alerta",
            "titulo": f"Calor intenso en {muni} ({temp_max:.1f} °C)",
            "accion": "Programar corte antes de las 9:00 a.m. y resguardar rejas bajo sombra ventilada para evitar pérdida de peso.",
        })
    elif temp_max >= 30.5:
        reglas.append({
            "nivel": "precaucion",
            "titulo": f"Tarde cálida en {muni} ({temp_max:.1f} °C)",
            "accion": "Embarcar el mismo día del corte y evitar dejar fruta expuesta al sol directo en cabecera de parcela.",
        })
    else:
        reglas.append({
            "nivel": "optimo",
            "titulo": f"Temperatura favorable en {muni} ({temp_max:.1f} °C)",
            "accion": "Condición térmica benigna para cosecha y traslado con mínima deshidratación.",
        })

    if lluvia_mm >= 20.0 or humedad_pct >= 80.0:
        reglas.append({
            "nivel": "precaucion",
            "titulo": f"Humedad elevada ({humedad_pct:.0f}% y {lluvia_mm:.1f} mm)",
            "accion": "No empacar fruta mojada; revisar drenaje entre surcos y vigilar manchas por hongos postcosecha.",
        })
    else:
        reglas.append({
            "nivel": "optimo",
            "titulo": f"Ventana seca para corte limpio ({lluvia_mm:.1f} mm)",
            "accion": "Piso firme para ingreso de camioneta y bajo riesgo de pudrición en reja durante el viaje.",
        })

    deficit_mm = round(max(0.0, et0_mm - lluvia_mm), 1)
    lamina_dia = round(deficit_mm / 7.0, 1)
    reglas.append({
        "nivel": "precaucion" if deficit_mm > 22.0 else "optimo",
        "titulo": f"Reposición de agua sugerida: {lamina_dia:.1f} mm por día",
        "accion": f"En 7 días el cultivo evapora {et0_mm:.1f} mm y recibe {lluvia_mm:.1f} mm de lluvia (déficit neto de {deficit_mm:.1f} mm).",
    })
    return reglas


def evaluar_clima_agronomico_municipio(
    df_clima_diario: pd.DataFrame, municipio: str
) -> dict[str, object]:
    """Resume los últimos 7 días reales del municipio y emite 3 avisos de manejo."""
    sub = (
        df_clima_diario[df_clima_diario["zona_agricola"] == municipio]
        .sort_values("fecha")
        .tail(7)
    )
    if sub.empty:
        sub = df_clima_diario.sort_values("fecha").tail(7)
    temp_max = round(float(sub["temperatura_max_c"].max()), 1)
    temp_med = round(float(sub["temperatura_media_c"].mean()), 1)
    lluvia_7d = round(float(sub["precipitacion_acumulada_mm"].sum()), 1)
    hum_med = round(float(sub["humedad_relativa_pct"].mean()), 1)
    et0_7d = round(float(sub["evapotranspiracion_mm"].sum()), 1)
    return {
        "municipio": municipio,
        "fecha_corte": str(sub["fecha"].max()),
        "temp_max_7d_c": temp_max,
        "temp_media_7d_c": temp_med,
        "lluvia_acumulada_7d_mm": lluvia_7d,
        "humedad_media_7d_pct": hum_med,
        "evapotranspiracion_7d_mm": et0_7d,
        "recomendaciones": _generar_reglas_agronomicas(
            temp_max, lluvia_7d, hum_med, et0_7d, municipio
        ),
    }


def comparar_rentabilidad_cultivos_municipio(
    df_oro: pd.DataFrame,
    df_precios_diario: pd.DataFrame,
    df_rutas: pd.DataFrame,
    municipio: str,
) -> pd.DataFrame:
    """Compara los 4 cultivos en el municipio con precio vigente y ventana dorada."""
    ruta_opt = (
        df_rutas[df_rutas["nodo_productor"] == municipio]
        .sort_values("costo_flete_mxn_kg")
        .iloc[0]
    )
    flete_muni = float(ruta_opt["costo_flete_mxn_kg"])
    filas: list[dict[str, str | float]] = []
    for cultivo in sorted(df_oro["cultivo"].unique()):
        _, info_est = calcular_calendario_estacional(df_oro, cultivo, "Colima")
        sub_d = df_precios_diario[
            (df_precios_diario["cultivo"] == cultivo)
            & (df_precios_diario["central_abasto"] == "Colima")
        ]
        if not sub_d.empty:
            precio_hoy = float(sub_d.sort_values("fecha").iloc[-1]["precio_mayorista_mxn_kg"])
        else:
            precio_hoy = float(
                df_oro[(df_oro["cultivo"] == cultivo) & (df_oro["central_abasto"] == "Colima")][
                    "precio_mayorista_mxn_kg"
                ].iloc[-1]
            )
        var_med = float(
            df_oro[(df_oro["cultivo"] == cultivo) & (df_oro["central_abasto"] == "Colima")][
                "volatilidad_mensual_pct"
            ].mean()
        )
        filas.append({
            "Cultivo": cultivo,
            "Precio hoy en Colima ($/kg)": round(precio_hoy, 2),
            "Flete local estimado ($/kg)": round(flete_muni, 2),
            "Comportamiento de precio": _clasificar_estabilidad_campo(var_med),
            "Mejores meses para vender": formatear_meses_espanol(info_est["ventana_dorada"]),
            "Cuándo iniciar labor en campo": formatear_meses_espanol(info_est["meses_accion_campo"]),
        })
    return pd.DataFrame(filas)


def construir_hoja_trato_transparente(
    df_liq: pd.DataFrame,
    res: dict[str, str | float | bool],
    cultivo: str,
    comprador: str,
    fecha_sniim: str,
    sha256_lote: str,
) -> tuple[str, pd.DataFrame]:
    """Genera el comprobante auditable en texto plano y tabla CSV con sello SHA-256."""
    codigo_verif = str(sha256_lote)[:12].upper()
    total_libre = round(float(df_liq["pago_agropulse_total_mxn"].sum()), 2)
    total_coyote = round(float(df_liq["pago_coyote_total_mxn"].sum()), 2)
    total_extra = round(float(df_liq["ganancia_extra_productor_mxn"].sum()), 2)
    lineas_part = [
        f"  - {r['id_oferta']} ({r['municipio']}): {r['kilos_asignados']:.0f} kg "
        f"({r['kilos_asignados']/20.0:.1f} rejas) -> Recibe libre ${r['pago_agropulse_total_mxn']:,.2f} MXN "
        f"(+${r['ganancia_extra_productor_mxn']:,.2f} vs coyote)"
        for _, r in df_liq.iterrows()
    ]
    texto = "\n".join([
        "============================================================",
        "HOJA DE TRATO TRANSPARENTE - AGROPULSE COLIMA",
        "============================================================",
        f"Cultivo: {cultivo} | Boletin oficial SNIIM: {fecha_sniim}",
        f"Destino formal: {comprador}",
        f"Unidad asignada: {res['vehiculo_asignado']} ({res['peso_consolidado_kg']} kg totales)",
        f"Ruta de recoleccion: {res['distancia_circuito_recoleccion_km']} km | Merma estimada: {res['merma_estimada_pct']}%",
        "------------------------------------------------------------",
        f"Precio formal destino: ${res['precio_venta_comprador_kg']:.2f}/kg | Flete prorrateado: ${res['flete_unitario_mxn_kg']:.2f}/kg",
        f"Servicio AgroPulse ({COMISION_BROKERAGE_PCT}% solo al vender) | Referencia coyote (-{DESCUENTO_COYOTE_PCT:.0f}%): ${res['pago_coyote_referencia_kg']:.2f}/kg",
        f"PAGO NETO LIBRE AL PRODUCTOR: ${res['pago_neto_productor_kg']:.2f} MXN por kilo",
        "------------------------------------------------------------",
        "LIQUIDACION INDIVIDUAL POR PARTICIPANTE:",
        *lineas_part,
        "------------------------------------------------------------",
        f"Total libre para productores: ${total_libre:,.2f} MXN (vs ${total_coyote:,.2f} con coyote)",
        f"Dinero extra rescatado para las familias: +${total_extra:,.2f} MXN",
        f"Sello de verificacion de datos (SHA-256): {codigo_verif}",
        "============================================================",
    ])
    df_export = df_liq.rename(columns={
        "id_oferta": "Participante",
        "municipio": "Municipio",
        "calidad": "Calidad",
        "kilos_ofrecidos": "Kilos Ofertados",
        "kilos_asignados": "Kilos Embarcados",
        "distancia_km": "Distancia Carretera (km)",
        "pago_coyote_total_mxn": "Pago Coyote (MXN)",
        "pago_agropulse_total_mxn": "Pago Libre AgroPulse (MXN)",
        "ganancia_extra_productor_mxn": "Dinero Extra Rescatado (MXN)",
    }).copy()
    df_export["Sello Verificacion SHA256"] = codigo_verif
    return texto, df_export


def evaluar_proveedores_comprador_b2b(
    df_rutas: pd.DataFrame,
    df_clima_diario: pd.DataFrame,
    comprador: str,
) -> tuple[pd.DataFrame, dict[str, float | str]]:
    """Ordena los 10 municipios proveedores por frescura y ahorro de merma en anaquel."""
    info_c = COMPRADORES_ANCLA_COLIMA[comprador]
    demanda_kg = float(info_c["demanda_lote_kg"])
    temps = (
        df_clima_diario.sort_values("fecha")
        .groupby("zona_agricola")["temperatura_max_c"]
        .last()
        .to_dict()
    )
    sub_r = df_rutas[df_rutas["comprador_ancla"] == comprador].copy()
    filas: list[dict[str, str | float]] = []
    for _, r in sub_r.iterrows():
        muni = str(r["nodo_productor"])
        dist = float(r["distancia_vial_km"])
        t_min = float(r["tiempo_traslado_min"])
        t_c = float(temps.get(muni, 30.5))
        merma_dir = estimar_merma_transporte_pct(dist, t_c, demanda_kg > 3500.0)
        merma_trad = round(min(18.0, merma_dir + 4.8), 2)
        ahorro_pct = round(merma_trad - merma_dir, 2)
        filas.append({
            "Municipio Proveedor": muni,
            "Tiempo en Carretera (min)": round(t_min, 1),
            "Distancia Real (km)": round(dist, 2),
            "Temperatura Actual (°C)": round(t_c, 1),
            "Merma Directa AgroPulse (%)": merma_dir,
            "Merma Cadena Tradicional (%)": merma_trad,
            "Ahorro en Anaquel (%)": ahorro_pct,
            "Flete Estimado ($/kg)": round(float(r["costo_flete_mxn_kg"]), 2),
        })
    df_prov = (
        pd.DataFrame(filas)
        .sort_values(["Tiempo en Carretera (min)", "Merma Directa AgroPulse (%)"])
        .reset_index(drop=True)
    )
    mejor = df_prov.iloc[0]
    kilos_salvados = round(demanda_kg * (float(mejor["Ahorro en Anaquel (%)"]) / 100.0), 1)
    resumen = {
        "municipio_mas_fresco": str(mejor["Municipio Proveedor"]),
        "tiempo_minimo_min": float(mejor["Tiempo en Carretera (min)"]),
        "merma_minima_pct": float(mejor["Merma Directa AgroPulse (%)"]),
        "kilos_fruta_salvados_por_pedido": kilos_salvados,
        "demanda_pedido_kg": demanda_kg,
    }
    return df_prov, resumen
