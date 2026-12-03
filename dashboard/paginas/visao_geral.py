import streamlit as st
import pandas as pd
from pathlib import Path

st.title("Visão Geral")
st.caption("Principais indicadores do TravelMate Analytics")

pasta_dados = Path(__file__).parent.parent / "dados"

consulta_1 = pd.read_excel(pasta_dados / "consulta_01.xlsx")  # comentários por tema
consulta_2 = pd.read_excel(pasta_dados / "consulta_02.xlsx")  # objeções do público
consulta_4 = pd.read_excel(pasta_dados / "consulta_04.xlsx")  # países citados
consulta_5 = pd.read_excel(pasta_dados / "consulta_05.xlsx")  # Instagram por mês

# Card 1: soma de toda a coluna "total_comentarios"
total_comentarios = int(consulta_1["total_comentarios"].sum())

# Card 2: objeção que mais aparece

objecoes = consulta_2[~consulta_2["categoria_objecao"].str.startswith("7.")]
objecoes = objecoes.sort_values("qtd_mencoes", ascending=False)
top_objecao = objecoes.iloc[0]

nome_objecao = top_objecao["categoria_objecao"].split(". ")[1]
mencoes_objecao = int(top_objecao["qtd_mencoes"])

# Card 3: país mais citado (mesma lógica: ordenar e pegar a primeira linha)
paises = consulta_4.sort_values("mencoes", ascending=False)
top_pais = paises.iloc[0]
nome_pais = top_pais["pais_citado"]
mencoes_pais = int(top_pais["mencoes"])

# Card 4: interações por post do último mês

ultimo_mes = consulta_5.iloc[-1]
mes_anterior = consulta_5.iloc[-2]
interacoes = round(ultimo_mes["interacoes_por_post"], 1)
variacao = round(
    ultimo_mes["interacoes_por_post"] - mes_anterior["interacoes_por_post"], 1
)

# Card 5: posição no ranking da rede (a coluna já vem pronta, ex.: "3º de 10")
ranking = ultimo_mes["ranking_rede"]

# Linha 1 (3 cards)
col1, col2, col3 = st.columns(3)

# .replace(",", ".") troca a vírgula do milhar por ponto: 12,345 -> 12.345
col1.metric("Comentários analisados", f"{total_comentarios:,}".replace(",", "."))

col2.metric(
    "Objeção nº 1 do público",
    nome_objecao,
    delta=f"{mencoes_objecao} menções",
    delta_color="off",  # "off" deixa o texto cinza, sem seta verde/vermelha
)

col3.metric(
    "País mais citado",
    nome_pais,
    delta=f"{mencoes_pais} menções",
    delta_color="off",
)

# Linha 2 (2 cards)
col4, col5 = st.columns(2)

# delta=variacao: se for positivo aparece verde com seta para cima, se negativo, vermelho
col4.metric("Interações por post (último mês)", interacoes, delta=variacao)

col5.metric("Posição no ranking da rede", ranking)