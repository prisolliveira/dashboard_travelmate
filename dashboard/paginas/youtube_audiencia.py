import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

st.title("YouTube: Audiência")
st.caption("O que o público comenta e teme sobre intercâmbio · comentários públicos do YouTube")

pasta_dados = Path(__file__).parent.parent / "dados"

consulta_1 = pd.read_excel(pasta_dados / "consulta_01.xlsx")  # comentários por tema
consulta_2 = pd.read_excel(pasta_dados / "consulta_02.xlsx")  # medos, dúvidas e objeções
consulta_3 = pd.read_excel(pasta_dados / "consulta_03.xlsx")  # mitos e leads desqualificados
consulta_4 = pd.read_excel(pasta_dados / "consulta_04.xlsx")  # países citados

AZUL = "#3B8FD0"
VERDE = "#2A9D8F"
LARANJA = "#E08A3C"

# Rótulos curtos para o eixo dos gráficos (o nome completo aparece ao passar o mouse)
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

# Nomes legíveis para as três colunas da consulta 3
TIPOS_MITO = {
    "mito_intercambio_gratis": "“Intercâmbio de graça”",
    "mito_sem_ingles": "“Sem inglês”",
    "busca_apenas_trabalho_imigracao": "Só trabalho ou imigração",
}


def numero_br(valor, casas=0):
    """Formata no padrão brasileiro: 3403 -> 3.403 e 22.8 -> 22,8."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def nome_categoria(texto):
    """'1. Custo e Planejamento Financeiro' -> ('1', 'Custo e Planejamento Financeiro')."""
    if ". " in texto:
        prefixo, nome = texto.split(". ", 1)
        return prefixo, nome
    return "", texto


def ajustar(fig, n_barras=None):
    """Padrão visual dos gráficos: separadores brasileiros e margens enxutas."""
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=30, t=50, b=10),
        legend_title_text="",
    )
    if n_barras:
        fig.update_layout(height=max(260, 70 + 42 * n_barras))
    return fig


def barras_h(dados, valor, categoria, ordem, titulo, cor, fmt=",.0f", hover=None):
    """Barras horizontais, com a categoria de maior valor no topo."""
    fig = px.bar(
        dados, x=valor, y=categoria, orientation="h",
        text=valor, title=titulo, hover_name=hover,
    )
    fig.update_traces(
        marker_color=cor,
        texttemplate="%{text:" + fmt + "}",
        textposition="outside",
        cliponaxis=False,
    )
    fig.update_yaxes(categoryorder="array", categoryarray=list(ordem)[::-1], title=None)
    fig.update_xaxes(title=None)
    return ajustar(fig, len(ordem))


aba1, aba2, aba3, aba4 = st.tabs(
    ["Temas", "Dúvidas e objeções", "Mitos e leads", "Destinos"]
)

# Consulta 1: comentários por tema
c1 = consulta_1.sort_values("total_comentarios", ascending=False)
ordem_temas = c1["tema_pesquisa"].tolist()
base1 = int(c1["total_comentarios"].sum())

with aba1:
    st.subheader("Quais temas geram mais debate?")
    st.caption(
        f"Base: {numero_br(base1)} comentários públicos, agrupados pelo tema da busca. "
        "Compare o volume (esquerda) com as curtidas médias (direita): "
        "muitos comentários nem sempre significam comentários que engajam."
    )

    col_a, col_b = st.columns(2)
    col_a.plotly_chart(
        barras_h(c1, "total_comentarios", "tema_pesquisa", ordem_temas,
                 "Comentários por tema", AZUL)
    )
    col_b.plotly_chart(
        barras_h(c1, "media_curtidas_por_comentario", "tema_pesquisa", ordem_temas,
                 "Curtidas médias por comentário", VERDE, fmt=",.1f")
    )

    # A rosca só faz sentido com poucas fatias
    if len(c1) <= 6:
        rosca = px.pie(
            c1, names="tema_pesquisa", values="percentual_volume",
            hole=0.5, title="Participação de cada tema no total de comentários",
        )
        rosca.update_traces(textinfo="label+percent")
        st.plotly_chart(ajustar(rosca))

    tema_volume = ordem_temas[0]
    tema_curtidas = c1.sort_values("media_curtidas_por_comentario", ascending=False).iloc[0]["tema_pesquisa"]
    if tema_volume == tema_curtidas:
        st.markdown(f"**Leitura:** **{tema_volume}** lidera tanto em volume quanto em curtidas médias.")
    else:
        st.markdown(
            f"**Leitura:** **{tema_volume}** tem mais comentários, "
            f"mas **{tema_curtidas}** tem a maior média de curtidas por comentário."
        )

# Consulta 2: medos, dúvidas e objeções
c2 = consulta_2.copy()
partes = [nome_categoria(t) for t in c2["categoria_objecao"]]
c2["prefixo"] = [p[0] for p in partes]
c2["nome"] = [p[1] for p in partes]
c2["rotulo"] = [ROTULOS_OBJECAO.get(p, n) for p, n in zip(c2["prefixo"], c2["nome"])]

base2 = int(c2["qtd_mencoes"].sum())

# "7. Outros" não é uma objeção: fica fora do ranking e aparece à parte
outros = c2[c2["prefixo"] == "7"]
obj = c2[c2["prefixo"] != "7"].sort_values("qtd_mencoes", ascending=False).copy()
ordem_obj = obj["rotulo"].tolist()

# Para comparar menções e curtidas na mesma escala, usamos a participação de cada categoria
obj["pct_mencoes"] = obj["qtd_mencoes"] / obj["qtd_mencoes"].sum() * 100
obj["pct_curtidas"] = obj["relevancia_likes"] / obj["relevancia_likes"].sum() * 100

with aba2:
    st.subheader("O que o público teme ou pergunta antes de fechar?")
    st.caption(
        f"Base: {numero_br(base2)} comentários públicos. Cada comentário entra em uma única categoria."
    )
    if not outros.empty:
        qtd_outros = int(outros["qtd_mencoes"].sum())
        st.caption(
            f"Outros assuntos e relatos gerais: {numero_br(qtd_outros)} comentários "
            f"({numero_br(qtd_outros / base2 * 100, 1)}% da base). "
            "Eles não são objeções e ficaram fora dos gráficos abaixo."
        )

    visao = st.radio("Visualização", ["Barras", "Treemap"], horizontal=True, key="visao_objecoes")

    if visao == "Barras":
        col_a, col_b = st.columns(2)
        col_a.plotly_chart(
            barras_h(obj, "qtd_mencoes", "rotulo", ordem_obj,
                     "Menções por categoria", AZUL, hover="nome")
        )

        comparacao = obj.melt(
            id_vars="rotulo", value_vars=["pct_mencoes", "pct_curtidas"],
            var_name="metrica", value_name="pct",
        )
        comparacao["metrica"] = comparacao["metrica"].map(
            {"pct_mencoes": "% das menções", "pct_curtidas": "% das curtidas"}
        )
        fig = px.bar(
            comparacao, x="pct", y="rotulo", color="metrica",
            barmode="group", orientation="h", text="pct",
            title="A mais citada é também a que mais engaja?",
            color_discrete_map={"% das menções": AZUL, "% das curtidas": LARANJA},
        )
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_yaxes(categoryorder="array", categoryarray=ordem_obj[::-1], title=None)
        fig.update_xaxes(title=None)
        col_b.plotly_chart(ajustar(fig, len(ordem_obj) * 2))
    else:
        arvore = px.treemap(
            obj, path=["rotulo"], values="qtd_mencoes",
            color="qtd_mencoes", color_continuous_scale="Blues",
            title="Peso de cada categoria nas menções",
        )
        arvore.update_traces(textinfo="label+value")
        arvore.update_coloraxes(showscale=False)
        st.plotly_chart(ajustar(arvore))

    mais_citada = ordem_obj[0]
    mais_curtida = obj.sort_values("relevancia_likes", ascending=False).iloc[0]["rotulo"]
    if mais_citada == mais_curtida:
        st.markdown(f"**Leitura:** **{mais_citada.lower()}** é a objeção mais citada e também a que mais concentra curtidas.")
    else:
        st.markdown(
            f"**Leitura:** **{mais_citada.lower()}** é a objeção mais citada, "
            f"mas **{mais_curtida.lower()}** concentra mais curtidas."
        )

    with st.expander("Como estes comentários foram classificados"):
        st.markdown(
            "- A classificação usa **palavras-chave**, e o comentário vai para a "
            "**primeira categoria** que combinar.\n"
            "- Palavras amplas (como “anos”, “falar” ou “valor”) podem aparecer em outros "
            "sentidos e inflar algumas categorias.\n"
            "- Por isso, os números mostram uma **tendência**, e não uma contagem exata."
        )


# Consulta 3: mitos e leads desqualificados
c3 = consulta_3.sort_values("total_geral", ascending=False).copy()
ordem_c3 = c3["tema_pesquisa"].tolist()
colunas_pct = []
for coluna in TIPOS_MITO:
    c3[coluna + "_pct"] = c3[coluna] / c3["total_geral"] * 100
    colunas_pct.append(coluna + "_pct")

with aba3:
    st.subheader("Onde aparecem mitos e interesse fora do perfil?")
    st.caption(
        f"Base: {numero_br(int(c3['total_geral'].sum()))} comentários públicos. "
        "Os percentuais são sempre sobre o total de comentários de cada tema."
    )
    st.info(
        "As três contagens são independentes: um mesmo comentário pode aparecer em mais de "
        "um tipo. Por isso as barras não são empilhadas e os percentuais não devem ser somados."
    )

    longo = c3.melt(
        id_vars="tema_pesquisa", value_vars=colunas_pct,
        var_name="tipo", value_name="pct",
    )
    longo["tipo"] = longo["tipo"].str.replace("_pct", "", regex=False).map(TIPOS_MITO)

    barras = px.bar(
        longo, x="tema_pesquisa", y="pct", color="tipo", barmode="group",
        text="pct", title="Mitos e busca fora do perfil, por tema",
        category_orders={"tema_pesquisa": ordem_c3},
        color_discrete_sequence=[AZUL, LARANJA, VERDE],
    )
    barras.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    barras.update_xaxes(title=None)
    barras.update_yaxes(title="% dos comentários do tema")
    st.plotly_chart(ajustar(barras))

    matriz = c3.set_index("tema_pesquisa")[colunas_pct]
    matriz.columns = list(TIPOS_MITO.values())
    calor = px.imshow(
        matriz, text_auto=".1f", aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(color="% dos comentários"),
        title="Mapa de calor: tema × tipo (% dos comentários do tema)",
    )
    calor.update_xaxes(title=None)
    calor.update_yaxes(title=None)
    st.plotly_chart(ajustar(calor, len(ordem_c3)))

    tema_max = matriz.max(axis=1).idxmax()
    tipo_max = matriz.loc[tema_max].idxmax()
    st.markdown(
        f"**Leitura:** a maior concentração proporcional é {tipo_max} nos comentários do tema "
        f"**{tema_max}** ({numero_br(matriz.loc[tema_max, tipo_max], 1)}% deles)."
    )

    with st.expander("Tamanho da base por tema"):
        st.caption("Temas com poucos comentários têm percentuais menos confiáveis.")
        st.dataframe(
            c3[["tema_pesquisa", "total_geral"]].rename(
                columns={"tema_pesquisa": "Tema", "total_geral": "Comentários"}
            ),
            hide_index=True,
        )

# Consulta 4: países mais citados
c4 = consulta_4.copy()
c4["pais"] = c4["pais_citado"].map(lambda p: NOMES_PAISES.get(p, p))
c4 = c4.sort_values("mencoes", ascending=False)
ordem_paises = c4["pais"].tolist()

with aba4:
    st.subheader("Quais destinos o público cita mais?")
    st.caption(
        f"Base: {numero_br(int(c4['mencoes'].sum()))} menções a países. "
        "Cada comentário conta para um único país (o primeiro que aparece na regra de classificação)."
    )

    col_a, col_b = st.columns(2)
    col_a.plotly_chart(
        barras_h(c4, "mencoes", "pais", ordem_paises, "Menções por país", AZUL)
    )
    col_b.plotly_chart(
        barras_h(c4, "total_likes", "pais", ordem_paises, "Curtidas nos comentários", VERDE)
    )

    pais_curtido = c4.sort_values("total_likes", ascending=False).iloc[0]["pais"]
    if ordem_paises[0] == pais_curtido:
        st.markdown(f"**Leitura:** **{ordem_paises[0]}** é o destino mais citado e também o que mais recebe curtidas.")
    else:
        st.markdown(
            f"**Leitura:** **{ordem_paises[0]}** é o destino mais citado, "
            f"mas **{pais_curtido}** recebe mais curtidas nos comentários."
        )