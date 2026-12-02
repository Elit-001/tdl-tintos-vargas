"""Componentes visuales y sistema SaaS del Panel Admin / Negocio de AgroPulse OS.

Provee la barra lateral fija en verde bosque (#1B4D3E), estilos BaseWeb para
controles ejecutivos, tarjetas KPI uniformes, topbar, veredicto de salud financiera
y estandarizacion de graficas Plotly sin emojis.
"""

import plotly.graph_objects as go
import streamlit as st

ICONOS_ADMIN_SVG: dict[str, str] = {
    "wallet": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/>'
        '<path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>'
    ),
    "trending": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/>'
        '<polyline points="16 7 22 7 22 13"/></svg>'
    ),
    "truck": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/>'
        '<path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/>'
        '<circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>'
    ),
    "package": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M16.5 9.4 7.55 4.24"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>'
        '<polyline points="3.29 7 12 12 20.71 7"/><line x1="12" y1="22" x2="12" y2="12"/></svg>'
    ),
    "calendar": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/>'
        '<line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>'
    ),
}

CSS_OCULTAR_SIDEBAR_PORTAL: str = """
<style>
section[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}
.main div[data-testid="stFormSubmitButton"] > button {
    min-height: 44px !important;
    border-radius: 12px !important;
    border: 1px solid #B8C9BE !important;
    background-color: #FFFFFF !important;
    color: #1B3328 !important;
    font-weight: 700 !important;
}
.main div[data-testid="stFormSubmitButton"] > button p {
    color: #1B3328 !important;
}
.main div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #EAF0EC !important;
    border-color: #1B4332 !important;
}
</style>
"""

CSS_PANEL_ADMIN_SAAS: str = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, .stApp {
    background-color: #F6F7F4 !important;
    color: #18221D !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-variant-numeric: tabular-nums;
}
h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
    color: #18221D !important;
    letter-spacing: -0.02em;
}
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1280px !important;
}
#MainMenu, footer, .stDeployButton, [data-testid="stDeployButton"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 1.4rem !important;
    visibility: visible !important;
}

/* Barra lateral fija en verde bosque profundo */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #143A2F 0%, #1B4D3E 100%) !important;
    border-right: 1px solid #0E2B23 !important;
    min-width: 266px !important;
}
section[data-testid="stSidebar"] * { color: #F6F7F4; }
section[data-testid="stSidebar"] div[data-testid="stButton"] > button {
    min-height: 44px !important;
    border-radius: 10px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    padding: 0.5rem 0.9rem !important;
    font-size: 0.93rem !important;
    box-shadow: none !important;
    transition: all 0.14s ease;
}
section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"] {
    background-color: rgba(255, 255, 255, 0.06) !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    color: #EAF3EE !important;
}
section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"] p {
    color: #EAF3EE !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="secondary"]:hover {
    background-color: rgba(255, 255, 255, 0.14) !important;
    border-color: rgba(255, 255, 255, 0.28) !important;
}
section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {
    background-color: #FFFFFF !important;
    border: 1px solid #FFFFFF !important;
    border-left: 5px solid #C97A10 !important;
    color: #143A2F !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.16) !important;
}
section[data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] p {
    color: #143A2F !important;
    font-weight: 800 !important;
}

/* Tarjetas blancas elevadas */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D8DFD9 !important;
    border-radius: 12px !important;
    box-shadow: 0 2px 8px rgba(24, 34, 29, 0.04) !important;
}

/* Botones, sliders, radios y selectores en verde bosque */
.main div[data-testid="stButton"] > button {
    min-height: 44px !important;
    border-radius: 10px !important;
    font-size: 0.92rem !important;
    font-weight: 700 !important;
    background-color: #FFFFFF !important;
    border: 1px solid #D8DFD9 !important;
    color: #18221D !important;
}
.main div[data-testid="stButton"] > button p { color: #18221D !important; }
.main div[data-testid="stButton"] > button:hover {
    background-color: #EAF3EE !important;
    border-color: #1B4D3E !important;
}
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div {
    background-color: #D8DFD9 !important;
}
div[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
    background-color: #1B4D3E !important;
    border: 2px solid #FFFFFF !important;
    box-shadow: 0 1px 4px rgba(24, 34, 29, 0.25) !important;
}
div[data-testid="stSlider"] [data-testid="stThumbValue"] {
    color: #1B4D3E !important;
    font-weight: 700 !important;
}
div[data-testid="stSlider"] [data-baseweb="slider"] > div > div > div:first-child {
    background-color: #1B4D3E !important;
}
div[data-testid="stRadio"] label,
div[data-testid="stWidgetLabel"] p {
    color: #18221D !important;
    font-weight: 600 !important;
}
div[data-testid="stRadio"] input:checked + div {
    background-color: #1B4D3E !important;
    border-color: #1B4D3E !important;
}
div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border-color: #D8DFD9 !important;
    border-radius: 10px !important;
    color: #18221D !important;
}
div[data-baseweb="select"] > div:focus-within {
    border-color: #1B4D3E !important;
    box-shadow: 0 0 0 1px #1B4D3E !important;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #D8DFD9 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    background-color: #FFFFFF !important;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #ECEFE9;
    padding: 5px;
    border-radius: 12px;
    border: 1px solid #D8DFD9;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 9px !important;
    padding: 8px 16px !important;
    font-weight: 600 !important;
    color: #526058 !important;
}
.stTabs [aria-selected="true"] {
    background-color: #FFFFFF !important;
    color: #1B4D3E !important;
    font-weight: 800 !important;
    box-shadow: 0 1px 4px rgba(24, 34, 29, 0.08);
}
.stTabs [data-baseweb="tab-highlight"] {
    background-color: #1B4D3E !important;
}
</style>
"""


def inyectar_estilos_admin(mostrar_sidebar: bool) -> None:
    """Inyecta el CSS SaaS ejecutivo cuando el Admin esta activo u oculta el sidebar."""
    if mostrar_sidebar:
        st.markdown(CSS_PANEL_ADMIN_SAAS, unsafe_allow_html=True)
    else:
        st.markdown(CSS_OCULTAR_SIDEBAR_PORTAL, unsafe_allow_html=True)


def aplicar_estilo_plotly(fig: go.Figure, altura: int = 330, titulo: str = "") -> go.Figure:
    """Estandariza graficos Plotly de barras y comparativas con paleta AgroPulse."""
    fig.update_layout(
        title=(
            {
                "text": titulo,
                "font": {
                    "size": 15,
                    "family": "Plus Jakarta Sans, Inter, sans-serif",
                    "color": "#18221D",
                },
                "x": 0.01,
                "y": 0.96,
            }
            if titulo
            else None
        ),
        height=altura,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font={"family": "Inter, sans-serif", "size": 12, "color": "#18221D"},
        margin={"l": 18, "r": 18, "t": 54 if titulo else 30, "b": 20},
        hovermode="x unified",
        hoverlabel={
            "bgcolor": "#FFFFFF",
            "bordercolor": "#D8DFD9",
            "font": {"family": "Inter, sans-serif", "size": 12, "color": "#18221D"},
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "bgcolor": "rgba(255,255,255,0)",
            "font": {"size": 11, "color": "#526058"},
        },
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#D8DFD9",
        tickfont={"size": 11, "color": "#526058"},
        title_font={"size": 12, "color": "#526058"},
    )
    fig.update_yaxes(
        gridcolor="#E6EBE7",
        gridwidth=1,
        zerolinecolor="#D8DFD9",
        tickfont={"size": 11, "color": "#526058"},
        title_font={"size": 12, "color": "#526058"},
    )
    return fig


def renderizar_marca_sidebar() -> None:
    """Dibuja la cabecera de marca AgroPulse OS en la barra lateral."""
    svg_logo = (
        '<svg width="32" height="32" viewBox="0 0 32 32" fill="none" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<rect width="32" height="32" rx="8" fill="#FFFFFF"/>'
        '<path d="M8 21L13 14.5L17.5 18L24 10" stroke="#143A2F" '
        'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="24" cy="10" r="2.5" fill="#C97A10"/></svg>'
    )
    html = (
        '<div style="padding:2px 2px 16px 2px;border-bottom:1px solid rgba(255,255,255,0.16);'
        'margin-bottom:14px;">'
        '<div style="display:flex;align-items:center;gap:11px;">'
        f"{svg_logo}"
        '<div><div style="font-size:1.18rem;font-weight:800;color:#FFFFFF;'
        'letter-spacing:-0.02em;line-height:1.1;">AgroPulse OS</div>'
        '<div style="font-size:0.72rem;color:#C4DBD0;font-weight:600;letter-spacing:0.06em;'
        'text-transform:uppercase;margin-top:2px;">Plataforma Colima</div></div>'
        "</div></div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def renderizar_topbar_workspace(ruta: str, titulo: str, fecha_datos: str, badge_extra: str) -> None:
    """Dibuja la barra superior ejecutiva con breadcrumb y pildoras de estado."""
    html = (
        '<div style="background:#FFFFFF;border:1px solid #D8DFD9;border-radius:12px;'
        'padding:16px 22px;margin-bottom:18px;display:flex;justify-content:space-between;'
        'align-items:center;flex-wrap:wrap;gap:12px;'
        'box-shadow:0 2px 8px rgba(24,34,29,0.04);">'
        '<div>'
        f'<div style="font-size:0.76rem;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:0.06em;color:#1B4D3E;">{ruta}</div>'
        f'<div style="font-size:1.45rem;font-weight:800;color:#18221D;line-height:1.2;'
        f'margin-top:2px;">{titulo}</div></div>'
        '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">'
        '<span style="display:inline-flex;align-items:center;gap:6px;background:#EAF3EE;'
        'color:#143A2F;border:1px solid #C6DDD1;padding:6px 12px;border-radius:999px;'
        'font-size:0.8rem;font-weight:700;">'
        '<span style="width:7px;height:7px;border-radius:50%;background:#246A54;'
        f'display:inline-block;"></span>SNIIM al {fecha_datos}</span>'
        '<span style="background:#ECEFE9;color:#18221D;border:1px solid #D8DFD9;'
        f'padding:6px 12px;border-radius:999px;font-size:0.8rem;font-weight:700;">'
        f"{badge_extra}</span></div></div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def renderizar_encabezado_seccion(titulo: str, subtitulo: str) -> None:
    """Dibuja un encabezado con subtitulo breve de 1 linea sobre cada grafica o tabla."""
    html = (
        '<div style="margin:12px 0 8px 0;">'
        f'<div style="font-size:1.04rem;font-weight:800;color:#18221D;line-height:1.25;">{titulo}</div>'
        f'<div style="font-size:0.86rem;color:#526058;margin-top:2px;line-height:1.4;">{subtitulo}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def renderizar_kpi_admin(
    titulo: str,
    valor: str,
    subtitulo: str,
    acento: str = "#1B4D3E",
    icono: str = "trending",
    badge: str = "",
) -> None:
    """Renderiza una tarjeta KPI ejecutiva de altura uniforme con icono SVG."""
    svg = ICONOS_ADMIN_SVG.get(icono, ICONOS_ADMIN_SVG["trending"])
    badge_html = (
        f'<span style="background:#EAF3EE;color:#143A2F;border:1px solid #C6DDD1;'
        f'font-size:0.74rem;font-weight:700;padding:2px 8px;border-radius:999px;">{badge}</span>'
        if badge
        else ""
    )
    html = (
        f'<div style="background:#FFFFFF;border:1px solid #D8DFD9;'
        f'border-top:3px solid {acento};border-radius:12px;padding:16px 18px;'
        'min-height:126px;display:flex;flex-direction:column;justify-content:space-between;'
        'box-sizing:border-box;box-shadow:0 2px 8px rgba(24,34,29,0.04);">'
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
        f'<span style="font-size:0.75rem;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:0.04em;color:#526058;">{titulo}</span>'
        f'<span style="color:{acento};">{svg}</span></div>'
        f'<div style="font-size:1.68rem;font-weight:800;color:#18221D;margin:2px 0 6px 0;'
        f'font-variant-numeric:tabular-nums;line-height:1.15;">{valor}</div>'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">'
        f'<span style="font-size:0.83rem;font-weight:600;color:#526058;'
        f'font-variant-numeric:tabular-nums;">{subtitulo}</span>{badge_html}</div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def renderizar_veredicto_ejecutivo(etiqueta: str, texto_html: str, acento: str = "#1B4D3E") -> None:
    """Dibuja la franja ejecutiva de salud financiera con acento lateral de 4px."""
    html = (
        f'<div style="background:#FFFFFF;border:1px solid #D8DFD9;border-left:4px solid {acento};'
        'border-radius:12px;padding:14px 18px;margin:14px 0 18px 0;'
        'box-shadow:0 2px 8px rgba(24,34,29,0.04);">'
        f'<div style="font-size:0.72rem;font-weight:800;text-transform:uppercase;'
        f'letter-spacing:0.06em;color:{acento};margin-bottom:4px;">{etiqueta}</div>'
        f'<div style="font-size:0.95rem;color:#18221D;line-height:1.5;">{texto_html}</div></div>'
    )
    st.markdown(html, unsafe_allow_html=True)
