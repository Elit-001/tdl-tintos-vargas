"""Sistema de Diseño Visual 'Campo Profesional' e Íconos Vectoriales SVG Limpios.

Fuerza contraste claro legible (#162920 sobre #F6F8F5 / #FFFFFF), pestañas con
acento verde bosque (#1B4332), barra de progreso verde (#2D6A4F), tarjetas de
altura uniforme y librería de íconos vectoriales SVG con cero emojis.
"""

import streamlit as st

PALETA_CAMPO: dict[str, str] = {
    "fondo": "#F6F8F5",
    "bosque": "#163327",
    "hoja": "#2D6A4F",
    "ambar": "#C86D1F",
    "alerta": "#B42318",
    "borde": "#CBD8CF",
    "texto": "#162920",
    "subtexto": "#2F483B",
}

ICONOS_SVG: dict[str, str] = {
    "hoja": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>',
    "calendario": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>',
    "termometro": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/></svg>',
    "camion": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>',
    "dinero": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="12" x="2" y="6" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/></svg>',
    "escudo": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
    "alerta": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>',
    "tienda": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m2 7 4.41-4.41A2 2 0 0 1 7.83 2h8.34a2 2 0 0 1 1.42.59L22 7"/><path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><path d="M15 22v-4a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v4"/><path d="M2 7h20"/></svg>',
    "trato": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" x2="8" y1="13" y2="13"/><line x1="16" x2="8" y1="17" y2="17"/></svg>',
    "grafica": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" x2="18" y1="20" y2="10"/><line x1="12" x2="12" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="14"/></svg>',
}

CSS_BASE_AGROPULSE: str = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, .stApp {
    background-color: #F6F8F5 !important;
    color: #162920 !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { padding-top: 1.3rem !important; padding-bottom: 2.5rem !important; max-width: 1260px; }

/* Etiquetas, textos de radio, sliders y párrafos en verde oscuro nítido */
label,
div[data-testid="stWidgetLabel"] p,
div[data-testid="stWidgetLabel"] span,
div[data-testid="stRadio"] label p,
div[data-testid="stRadio"] div[role="radiogroup"] label,
div[data-testid="stSlider"] label p,
div[data-testid="stNumberInput"] label p,
div[data-testid="stSelectbox"] label p,
div[data-testid="stMarkdownContainer"] p,
div[data-testid="stMarkdownContainer"] li {
    color: #1B3328 !important;
    font-weight: 600;
}
div[data-testid="stMarkdownContainer"] p,
div[data-testid="stMarkdownContainer"] li { font-weight: 500; }

/* Superficies claras para selectores, inputs numéricos y menús desplegables */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-baseweb="base-input"],
div[data-testid="stNumberInputContainer"] {
    background-color: #FFFFFF !important;
    color: #162920 !important;
    border: 1px solid #CBD8CF !important;
    border-radius: 10px !important;
}
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
div[data-baseweb="input"] input,
div[data-testid="stNumberInput"] input {
    color: #162920 !important;
    background-color: transparent !important;
    font-weight: 600 !important;
}
div[data-testid="stNumberInput"] button {
    background-color: #EAF0EC !important;
    color: #1B3328 !important;
    border: none !important;
}
ul[data-baseweb="menu"], div[data-baseweb="popover"] {
    background-color: #FFFFFF !important;
    color: #162920 !important;
    border: 1px solid #CBD8CF !important;
}
ul[data-baseweb="menu"] li { color: #162920 !important; background-color: #FFFFFF !important; }
ul[data-baseweb="menu"] li:hover { background-color: #EAF0EC !important; }

/* Pestañas limpias sin subrayado rojo */
div[data-testid="stTabs"] div[data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 2px solid #DCE6DF !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    background-color: #EAF0EC !important;
    border: 1px solid #CBD8CF !important;
    border-bottom: none !important;
    border-radius: 12px 12px 0 0 !important;
    padding: 10px 18px !important;
    color: #2F483B !important;
    font-weight: 700 !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] p {
    color: #2F483B !important;
    font-weight: 700 !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background-color: #1B4332 !important;
    color: #FFFFFF !important;
    border-color: #1B4332 !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] p {
    color: #FFFFFF !important;
}
div[data-testid="stTabs"] div[data-baseweb="tab-highlight"] {
    background-color: #1B4332 !important;
    height: 3px !important;
}

/* Barra de progreso en verde bosque sobre riel claro */
div[data-testid="stProgress"] div[role="progressbar"] {
    background-color: #DCE6DF !important;
    border-radius: 999px !important;
}
div[data-testid="stProgress"] div[role="progressbar"] > div > div > div,
div[data-testid="stProgress"] > div > div > div > div {
    background-color: #2D6A4F !important;
    border-radius: 999px !important;
}
div[data-testid="stProgress"] p {
    color: #1B3328 !important;
    font-weight: 700 !important;
}

/* Métricas, contenedores con borde, tablas y botones */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD8CF !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 12px rgba(22, 51, 39, 0.05) !important;
}
div[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #CBD8CF !important;
    border-radius: 16px !important;
    padding: 16px 18px !important;
    box-shadow: 0 4px 12px rgba(22, 51, 39, 0.05);
}
div[data-testid="stMetricLabel"] p { color: #2F483B !important; font-weight: 700 !important; }
div[data-testid="stMetricValue"] {
    font-variant-numeric: tabular-nums;
    font-weight: 800 !important;
    color: #163327 !important;
}
div[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD8CF !important;
    border-radius: 12px !important;
    padding: 4px !important;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 12px !important;
    border: 1px solid #B8C9BE !important;
    background-color: #FFFFFF !important;
    color: #1B3328 !important;
    font-weight: 700 !important;
    padding: 0.55rem 1.15rem !important;
}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
    background: linear-gradient(135deg, #163327 0%, #2D6A4F 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
}
.stButton > button[kind="primary"] p, .stDownloadButton > button[kind="primary"] p {
    color: #FFFFFF !important;
}

/* Encabezado y tarjetas reutilizables de altura uniforme */
.ap-banner {
    background: linear-gradient(135deg, #163327 0%, #1F4735 65%, #2D6A4F 100%);
    color: #F6F8F5;
    border-radius: 18px;
    padding: 22px 28px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
    box-shadow: 0 8px 24px rgba(22, 51, 39, 0.12);
}
.ap-banner h1 { margin: 0; font-size: 1.72rem; font-weight: 800; color: #FFFFFF !important; letter-spacing: -0.02em; }
.ap-banner p { margin: 4px 0 0 0; font-size: 0.95rem; color: #E2ECE5 !important; }
.ap-badge-verif {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.30);
    border-radius: 999px;
    padding: 7px 14px;
    font-size: 0.82rem;
    font-weight: 600;
    color: #FFFFFF !important;
}
.ap-card {
    background: #FFFFFF;
    border: 1px solid #CBD8CF;
    border-radius: 16px;
    padding: 16px 18px;
    margin-bottom: 12px;
    box-shadow: 0 4px 12px rgba(22, 51, 39, 0.05);
}
.ap-card-kpi {
    min-height: 152px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.ap-kpi-num {
    font-size: 1.52rem;
    line-height: 1.2;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    margin: 8px 0 6px 0;
    color: #162920;
}
.ap-sec-hdr {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 8px 0 4px 0;
    color: #163327;
}
.ap-sec-hdr h3 { margin: 0; font-size: 1.22rem; font-weight: 800; color: #163327 !important; }
.ap-optimo { background: #E6F3EC; color: #163D2A; border-left: 5px solid #2D6A4F; }
.ap-precaucion { background: #FDF2E4; color: #7C3D09; border-left: 5px solid #C86D1F; }
.ap-alerta { background: #FDECEB; color: #7F1810; border-left: 5px solid #B42318; }
</style>
"""


def inyectar_estilos_profesionales() -> None:
    """Inyecta la hoja de estilos clara y legible de AgroPulse en Streamlit."""
    st.markdown(CSS_BASE_AGROPULSE, unsafe_allow_html=True)


def renderizar_encabezado_confianza(fecha_actualizacion: str, corridas_ok: int) -> None:
    """Muestra el encabezado institucional cálido con sello de datos verificados."""
    icono = ICONOS_SVG["escudo"]
    html = (
        f'<div class="ap-banner">'
        f'<div><h1>AgroPulse Colima</h1></div>'
        f'<div class="ap-badge-verif">{icono}'
        f'<span>Datos oficiales verificados (SNIIM · Open-Meteo · OSRM) · Corte {fecha_actualizacion} ({corridas_ok} capturas)</span>'
        f'</div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def renderizar_titulo_seccion(clave_icono: str, titulo: str, subtitulo: str = "") -> None:
    """Renderiza un encabezado de sección con ícono vectorial SVG limpio."""
    svg = ICONOS_SVG.get(clave_icono, ICONOS_SVG["hoja"])
    sub_html = f'<p style="margin:2px 0 10px 0;color:#2F483B;font-size:0.93rem;">{subtitulo}</p>' if subtitulo else ""
    st.markdown(
        f'<div class="ap-sec-hdr"><span style="color:#2D6A4F;display:inline-flex;">{svg}</span>'
        f'<h3>{titulo}</h3></div>{sub_html}',
        unsafe_allow_html=True,
    )


def renderizar_tarjeta_kpi(
    clave_icono: str, etiqueta: str, valor: str, detalle: str, acento: str = "#2D6A4F"
) -> None:
    """Dibuja una tarjeta KPI con altura uniforme para evitar escalones entre columnas."""
    svg = ICONOS_SVG.get(clave_icono, ICONOS_SVG["dinero"])
    st.markdown(
        f'<div class="ap-card ap-card-kpi" style="border-top:4px solid {acento};">'
        f'<div style="display:flex;align-items:center;gap:8px;color:{acento};font-weight:700;font-size:0.86rem;">'
        f'{svg}<span>{etiqueta}</span></div>'
        f'<div class="ap-kpi-num">{valor}</div>'
        f'<div style="color:#2F483B;font-size:0.84rem;line-height:1.32;">{detalle}</div></div>',
        unsafe_allow_html=True,
    )


def renderizar_aviso_estado(nivel: str, titulo: str, detalle: str) -> None:
    """Renderiza un aviso semántico (optimo, precaucion, alerta) con alto contraste."""
    mapa_clase = {
        "optimo": ("ap-optimo", "hoja"),
        "precaucion": ("ap-precaucion", "termometro"),
        "alerta": ("ap-alerta", "alerta"),
        "warning": ("ap-precaucion", "alerta"),
        "success": ("ap-optimo", "escudo"),
    }
    clase_css, clave_ic = mapa_clase.get(nivel, ("ap-optimo", "hoja"))
    svg = ICONOS_SVG[clave_ic]
    st.markdown(
        f'<div class="ap-card {clase_css}" style="padding:14px 18px;">'
        f'<div style="display:flex;align-items:center;gap:8px;font-weight:800;font-size:0.95rem;margin-bottom:4px;">'
        f'{svg}<span>{titulo}</span></div>'
        f'<div style="font-size:0.9rem;line-height:1.42;">{detalle}</div></div>',
        unsafe_allow_html=True,
    )
