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
consulta_7 = pd.read_excel(pasta_dados / "consulta_07.xlsx")  # busca por mês (Trends)

# Rótulos curtos para caber no card (o nome completo aparece na legenda abaixo dele)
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

MESES = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril", 5: "maio", 6: "junho",
    7: "julho", 8: "agosto", 9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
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


def nome_categoria(texto):
    """'1. Custo e Planejamento Financeiro' -> ('1', 'Custo e Planejamento Financeiro')."""
    prefixo, nome = texto.split(". ", 1)
    return prefixo, nome


def nome_pais_ptbr(nome):
    return NOMES_PAISES.get(nome, nome)

# Card 1: soma de toda a coluna "total_comentarios"
total_comentarios = int(consulta_1["total_comentarios"].sum())

# Card 2: objeção que mais aparece (ignora a categoria "7. Outros Assuntos")
objecoes = consulta_2[~consulta_2["categoria_objecao"].str.startswith("7.")]
objecoes = objecoes.sort_values("qtd_mencoes", ascending=False)
top_objecao = objecoes.iloc[0]

prefixo_objecao, nome_objecao = nome_categoria(top_objecao["categoria_objecao"])
rotulo_objecao = ROTULOS_OBJECAO.get(prefixo_objecao, nome_objecao)
mencoes_objecao = int(top_objecao["qtd_mencoes"])

# Card 3: país mais citado
paises = consulta_4.sort_values("mencoes", ascending=False)
top_pais = paises.iloc[0]
nome_pais = nome_pais_ptbr(top_pais["pais_citado"])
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

# Card 6: mês de pico da busca por "intercâmbio" no Google Trends
trends_goias = consulta_7.dropna(subset=["interesse_goias"])
pico_goias = trends_goias.loc[trends_goias["interesse_goias"].idxmax()]
mes_pico_goias = MESES[int(pico_goias["mes"])]
indice_pico_goias = int(round(pico_goias["interesse_goias"]))

trends_brasil = consulta_7.dropna(subset=["interesse_brasil"])
pico_brasil = trends_brasil.loc[trends_brasil["interesse_brasil"].idxmax()]
mes_pico_brasil = MESES[int(pico_brasil["mes"])]


col1, col2, col3 = st.columns(3)

col1.metric("Comentários analisados", numero_br(total_comentarios))
col1.caption("Comentários públicos do YouTube sobre intercâmbio")

# As contagens ficam na legenda: o delta do st.metric mostra seta de
# crescimento, o que daria a ideia errada para uma simples contagem.
col2.metric("Objeção nº 1 do público", rotulo_objecao)
col2.caption(f"{nome_objecao} · {numero_br(mencoes_objecao)} menções")

col3.metric("País mais citado", nome_pais)
col3.caption(f"{numero_br(mencoes_pais)} menções")

col4, col5, col6 = st.columns(3)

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

col6.metric(
    "Mês de pico da busca em Goiás",
    mes_pico_goias.capitalize(),
    help=(
        "Mês em que a busca por 'intercâmbio' atinge o maior interesse em Goiás, "
        "segundo o Google Trends. O índice vai de 0 a 100 e é relativo, "
        "não é o número real de buscas."
    ),
)
col6.caption(
    f"Índice {indice_pico_goias} de 100 · No Brasil, o pico é em {mes_pico_brasil}"
)

st.divider()
st.subheader("Principais achados")

top_tema = consulta_1.sort_values("total_comentarios", ascending=False).iloc[0]
segunda_objecao = objecoes.iloc[1]
prefixo_segunda, nome_segunda_objecao = nome_categoria(segunda_objecao["categoria_objecao"])
rotulo_segunda = ROTULOS_OBJECAO.get(prefixo_segunda, nome_segunda_objecao)
top3_paises = ", ".join(nome_pais_ptbr(p) for p in paises["pais_citado"].head(3))

meses_top3 = int(consulta_5["top3"].astype(str).str.upper().eq("SIM").sum())
total_meses = len(consulta_5)
primeiro_mes_txt = formatar_mes(consulta_5.iloc[0]["mes_ref"])

achados = [
    f"**Demanda:** o tema com mais comentários é **{top_tema['tema_pesquisa']}**, "
    f"com {numero_br(top_tema['percentual_volume'], 1)}% do total analisado.",
    f"**Dúvidas do público:** a objeção mais citada é **{rotulo_objecao.lower()}** "
    f"({numero_br(mencoes_objecao)} menções), seguida de {rotulo_segunda.lower()} "
    f"({numero_br(int(segunda_objecao['qtd_mencoes']))}).",
    f"**Destinos:** os países mais citados são {top3_paises}.",
    f"**Instagram:** a unidade ficou no Top 3 da rede em {meses_top3} de {total_meses} meses "
    f"({primeiro_mes_txt} a {mes_atual_txt}).",
    f"**Sazonalidade:** a busca por intercâmbio em Goiás chega ao pico em {mes_pico_goias}.",
]
for achado in achados:
    st.markdown(f"- {achado}")

with st.expander("Como ler este painel"):
    st.markdown(
        "- **De onde vêm os dados:** comentários e vídeos públicos do YouTube, "
        "interesse de busca no Google Trends e métricas do Instagram cedidas pela Nina.\n"
        "- **Privacidade:** os autores dos comentários são anonimizados, e nenhum "
        "comentário individual é identificado.\n"
        "- **Limites:** os dados são uma amostra pública, e não o mercado inteiro; "
        "os comentários são classificados por palavras-chave (cada um entra em uma só "
        "categoria);"
        "os números do Instagram oscilam bastante de um mês para o outro.\n"
        "- **Ranking:** a posição compara a unidade Goiânia com outras unidades da "
        "rede TravelMate, e não com concorrentes."
    )
