import os
import streamlit as st

st.set_page_config(page_title="TravelMate Analytics", layout="wide")

st.markdown("""
<style>
    .block-container { padding-top: 3.5rem; }
    div[data-testid="stMetric"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2D7D63;
        border-radius: 10px;
        padding: 16px 20px;
        min-height: 135px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetric"] label {
        font-weight: 600;
        color: #475569;
    }
</style>
""", unsafe_allow_html=True)

col_titulo, col_logo = st.columns([5, 1], vertical_alignment="center")
with col_titulo:
    st.markdown("### ✈️ TravelMate · Inteligência de Mercado")
with col_logo:
    caminho_logo = "dashboard/logo_travelmate.png"
    if os.path.exists(caminho_logo):
        st.markdown("<div style=\"margin-top: 12px;\"></div>", unsafe_allow_html=True)
        st.image(caminho_logo, width=220)

pg = st.navigation(
    [
        st.Page("paginas/visao_geral.py", title="Visão Geral", default=True),
        st.Page("paginas/youtube_audiencia.py", title="YouTube: Audiência"),
        st.Page("paginas/youtube_conteudo.py", title="YouTube: Conteúdo"),
        st.Page("paginas/instagram.py", title="Instagram"),
        st.Page("paginas/trends.py", title="Google Trends"),
    ],
    position="top",
)
pg.run()
