import streamlit as st
import pandas as pd
from pathlib import Path

st.title("Visão Geral")
st.caption("Painel de inteligência de mercado · Nina Intercâmbio")

pasta_dados = Path(__file__).parent.parent / "dados"

consulta_1 = pd.read_excel(pasta_dados / "consulta_01.xlsx")  # comentários por tema
consulta_2 = pd.read_excel(pasta_dados / "consulta_02.xlsx")  # objeções do público
consulta_4 = pd.read_excel(pasta_dados / "consulta_04.xlsx")  # países citados
consulta_5 = pd.read_excel(pasta_dados / "consulta_05.xlsx")  # Instagram por mês

ROTULOS_OBJECAO = {
    "1": "Custo",
    "2": "Idioma",
    "3": "Medo e insegurança",
    "4": "Visto e burocracia",
    "5": "Limite de idade",
    "6": "Empregabilidade",
}

# A consulta 4 grava esses nomes sem acento
NOMES_PAISES = {
    "Australia": "Austrália",
    "Canada": "Canadá",
}


def numero_br(valor, casas=0):
    """Formata no padrão brasileiro: 3403 -> 3.403 e 22.8 -> 22,8."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_mes(valor):
    """Converte '2026-10' em '10/26'. Se o formato for outro, mostra como veio."""
    try:
        return pd.to_datetime(str(valor), format="%Y-%m").strftime("%m/%y")
    except (ValueError, TypeError):
        return str(valor)

# Card 1: soma de toda a coluna "total_comentarios"
total_comentarios = int(consulta_1["total_comentarios"].sum())

# Card 2: objeção que mais aparece (ignora a categoria "7. Outros Assuntos")
objecoes = consulta_2[~consulta_2["categoria_objecao"].str.startswith("7.")]
objecoes = objecoes.sort_values("qtd_mencoes", ascending=False)
top_objecao = objecoes.iloc[0]

prefixo_objecao, nome_objecao = top_objecao["categoria_objecao"].split(". ", 1)
rotulo_objecao = ROTULOS_OBJECAO.get(prefixo_objecao, nome_objecao)
mencoes_objecao = int(top_objecao["qtd_mencoes"])

# Card 3: país mais citado
paises = consulta_4.sort_values("mencoes", ascending=False)
top_pais = paises.iloc[0]
nome_pais = NOMES_PAISES.get(top_pais["pais_citado"], top_pais["pais_citado"])
mencoes_pais = int(top_pais["mencoes"])

# Card 4: interações por post (último mês, variação e média dos últimos 3 meses)
ultimo_mes = consulta_5.iloc[-1]
mes_anterior = consulta_5.iloc[-2]
interacoes = round(ultimo_mes["interacoes_por_post"], 1)
variacao = round(
    ultimo_mes["interacoes_por_post"] - mes_anterior["interacoes_por_post"], 1
)
media_3_meses = consulta_5.tail(3)["interacoes_por_post"].mean()

mes_atual_txt = formatar_mes(ultimo_mes["mes_ref"])
mes_anterior_txt = formatar_mes(mes_anterior["mes_ref"])

# Card 5: posição entre as unidades da rede (a coluna já vem pronta, ex.: "8º de 28")
ranking = ultimo_mes["ranking_rede"]


col1, col2, col3 = st.columns(3)

col1.metric("Comentários analisados", numero_br(total_comentarios))
col1.caption("Comentários públicos do YouTube sobre intercâmbio")

col2.metric("Objeção nº 1 do público", rotulo_objecao)
col2.caption(f"{nome_objecao} · {numero_br(mencoes_objecao)} menções")

col3.metric("País mais citado", nome_pais)
col3.caption(f"{numero_br(mencoes_pais)} menções")


col4, col5 = st.columns(2)

col4.metric(
    f"Interações por post ({mes_atual_txt})",
    numero_br(interacoes, 1),
    help=(
        "Total de interações dividido pelo número de posts do mês. "
        "A variação compara só com o mês anterior; como os resultados oscilam "
        "bastante, veja também a média dos últimos 3 meses."
    ),
)
col4.caption(f"Média dos últimos 3 meses: {numero_br(media_3_meses, 1)}")

col5.metric(
    f"Posição entre as unidades TravelMate ({mes_atual_txt})",
    ranking,
    help="Posição da unidade Goiânia no engajamento do mês, entre as unidades da rede TravelMate.",
)
col5.caption(
    "Posição relativa: também muda quando outras unidades melhoram "
    "ou quando o número de unidades da rede varia."
)