import os
import streamlit as st

st.set_page_config(page_title="TravelMate Analytics", layout="wide")

st.markdown("""
<style>
    .block-container { padding-top: 3.5rem; }

    /* Cards de Métricas com Alto Contraste (Modo Claro e Escuro) */
    div[data-testid="stMetric"] {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 6px solid #2D7D63;
        border-radius: 10px;
        padding: 18px 22px;
        min-height: 145px;
        box-shadow: 0 3px 6px rgba(0, 0, 0, 0.10);
    }
    div[data-testid="stMetric"] label,
    div[data-testid="stMetricLabel"] p {
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        color: #1E293B !important;
    }
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] > div {
        font-size: 2.25rem !important;
        font-weight: 800 !important;
        color: #0F172A !important;
    }

    /* Legendas explicativas adaptáveis ao tema (Claro e Escuro) */
    div[data-testid="stCaptionContainer"],
    div[data-testid="stCaptionContainer"] p {
        font-size: 0.95rem !important;
        font-weight: 500 !important;
        color: var(--text-color) !important;
        opacity: 0.85 !important;
        line-height: 1.4 !important;
    }

    /* Abas Internas Modernas (Estilo Segmented Control / Cápsula TravelMate) */
    div[data-testid="stTabs"] div[role="tablist"] {
        background-color: rgba(45, 125, 99, 0.08) !important;
        border: 1px solid rgba(45, 125, 99, 0.25) !important;
        border-radius: 14px !important;
        padding: 6px !important;
        gap: 6px !important;
        width: fit-content !important;
        margin-bottom: 1rem !important;
    }
    div[data-testid="stTabs"] button[role="tab"] {
        max-width: none !important;
        width: auto !important;
        padding: 8px 18px !important;
        border-radius: 10px !important;
        border: none !important;
        background-color: transparent !important;
        white-space: nowrap !important;
        transition: all 0.2s ease-in-out !important;
    }
    div[data-testid="stTabs"] button[role="tab"] p {
        max-width: none !important;
        overflow: visible !important;
        text-overflow: unset !important;
        white-space: nowrap !important;
        font-size: 0.98rem !important;
        font-weight: 600 !important;
        color: var(--text-color) !important;
    }
    div[data-testid="stTabs"] button[role="tab"]:hover {
        background-color: rgba(45, 125, 99, 0.16) !important;
    }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        background-color: #2D7D63 !important;
        box-shadow: 0 2px 8px rgba(45, 125, 99, 0.35) !important;
    }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    /* Oculta a linha inferior padrão antiga das abas */
    div[data-testid="stTabs"] div[data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] div[data-baseweb="tab-border"] {
        display: none !important;
    }

    /* Menu de Navegação Superior adaptável ao tema (Claro e Escuro) */
    header[data-testid="stHeader"] {
        background-color: var(--background-color) !important;
        border-bottom: 1px solid rgba(45, 125, 99, 0.35) !important;
    }
    a[data-testid="stTopNavLink"] {
        border-radius: 999px !important;
        padding: 6px 16px !important;
        margin: 0 4px !important;
        font-weight: 600 !important;
        color: var(--text-color) !important;
        border: 1px solid transparent !important;
        transition: all 0.2s ease-in-out !important;
    }
    a[data-testid="stTopNavLink"] span,
    a[data-testid="stTopNavLink"] p {
        color: var(--text-color) !important;
    }
    a[data-testid="stTopNavLink"]:hover {
        background-color: rgba(45, 125, 99, 0.15) !important;
        border-color: rgba(45, 125, 99, 0.5) !important;
        transform: translateY(-1px);
    }
    a[data-testid="stTopNavLink"][aria-current="page"],
    a[data-testid="stTopNavLink"][aria-current="page"] span,
    a[data-testid="stTopNavLink"][aria-current="page"] p {
        background-color: #2D7D63 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 8px rgba(45, 125, 99, 0.35) !important;
    }
</style>
""", unsafe_allow_html=True)

col_titulo, col_logo = st.columns([5, 1], vertical_alignment="center")
with col_titulo:
    st.markdown("### ✈️ TravelMate · Inteligência de Mercado")
with col_logo:
    caminho_logo = "dashboard/logo_travelmate.png"
    if os.path.exists(caminho_logo):
        st.markdown('<div style="margin-top: 12px;"></div>', unsafe_allow_html=True)
        st.image(caminho_logo, width=220)

pg = st.navigation(
    [
        st.Page("paginas/visao_geral.py", title="Visão Geral", icon=":material/dashboard:", default=True),
        st.Page("paginas/youtube_audiencia.py", title="YouTube: Audiência", icon=":material/forum:"),
        st.Page("paginas/youtube_conteudo.py", title="YouTube: Conteúdo", icon=":material/smart_display:"),
        st.Page("paginas/instagram.py", title="Instagram", icon=":material/photo_camera:"),
        st.Page("paginas/trends.py", title="Google Trends", icon=":material/trending_up:"),
    ],
    position="top",
)
pg.run()
