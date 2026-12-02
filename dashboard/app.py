import streamlit as st

st.set_page_config(page_title="TravelMate Analytics", page_icon="📊", layout="wide")

pg = st.navigation({
    "Menu": [
        st.Page("paginas/visao_geral.py", title="Visão Geral", icon="🏠", default=True),
        st.Page("paginas/youtube_audiencia.py", title="YouTube: Audiência", icon="💬"),
        st.Page("paginas/youtube_conteudo.py", title="YouTube: Conteúdo", icon="🎬"),
        st.Page("paginas/instagram.py", title="Instagram", icon="📸"),
        st.Page("paginas/trends.py", title="Google Trends", icon="📈"),
    ]
})
pg.run()