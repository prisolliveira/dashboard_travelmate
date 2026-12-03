import streamlit as st

st.set_page_config(page_title="TravelMate Analytics", layout="wide")

pg = st.navigation({
    "Menu": [
        st.Page("paginas/visao_geral.py", title="Visão Geral", default=True),
        st.Page("paginas/youtube_audiencia.py", title="YouTube: Audiência"),
        st.Page("paginas/youtube_conteudo.py", title="YouTube: Conteúdo"),
        st.Page("paginas/instagram.py", title="Instagram"),
        st.Page("paginas/trends.py", title="Google Trends"),
    ]
})
pg.run()

