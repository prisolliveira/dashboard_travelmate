from pathlib import Path
import pandas as pd
import streamlit as st

PASTA = Path(__file__).parent


@st.cache_data
def carregar(numero: int) -> pd.DataFrame:
    """Lê dados/consulta_<numero>.xlsx e padroniza os nomes das colunas."""
    caminho = PASTA / f"consulta_{numero:02d}.xlsx"
    df = pd.read_excel(caminho)
    df.columns = df.columns.str.strip().str.lower()
    return df