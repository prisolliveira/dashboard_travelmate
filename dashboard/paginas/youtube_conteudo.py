import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

st.title("YouTube: Conteúdo")
st.caption("Que temas e formatos de vídeo atraem audiência · referência do mercado, sem identificar canais")

pasta_dados = Path(__file__).parent.parent / "dados"

consulta_10 = pd.read_excel(pasta_dados / "consulta_10.xlsx")  # temas e formatos de vídeo

# A consulta grava esses nomes sem acento
NOMES_TEMAS = {
    "Australia": "Austrália",
    "Canada": "Canadá",
}

METRICAS = {
    "Views por dia": ("media_views_por_dia", ".1f"),
    "Engajamento (%)": ("media_engajamento_pct", ".2f"),
}


def numero_br(valor, casas=0):
    """Formata no padrão brasileiro: 3403 -> 3.403 e 22.8 -> 22,8."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def media_ponderada(dados, coluna):
    """Média da coluna ponderada pela quantidade de vídeos de cada combinação."""
    return (dados[coluna] * dados["qtd_videos"]).sum() / dados["qtd_videos"].sum()


def ajustar(fig, altura=None):
    """Padrão visual dos gráficos: separadores brasileiros e margens enxutas."""
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=30, t=50, b=10),
        legend_title_text="",
    )
    if altura:
        fig.update_layout(height=altura)
    return fig


df = consulta_10.copy()
df["tema_pesquisa"] = df["tema_pesquisa"].map(lambda t: NOMES_TEMAS.get(t, t))
df = df.dropna(subset=["media_views_por_dia", "media_engajamento_pct"])

st.markdown("#### Quão confiável é cada combinação?")
maximo = int(df["qtd_videos"].max())
if maximo > 1:
    minimo = st.slider(
        "Mostrar só combinações de tema e formato com pelo menos esta quantidade de vídeos",
        min_value=1, max_value=maximo, value=min(3, maximo),
    )
else:
    minimo = 1

total_combinacoes = len(df)
df = df[df["qtd_videos"] >= minimo].copy()

if df.empty:
    st.warning("Nenhuma combinação tem vídeos suficientes. Reduza o mínimo no filtro acima.")
    st.stop()

ocultas = total_combinacoes - len(df)
st.caption(
    f"Base: {numero_br(int(df['qtd_videos'].sum()))} vídeos em {len(df)} combinações de tema e formato. "
    + (f"{ocultas} combinações ficaram de fora por terem menos de {minimo} vídeos. " if ocultas else "")
    + "Médias de poucos vídeos são instáveis: um único vídeo muito popular pode distorcer o resultado."
)

ordem_temas = (
    df.groupby("tema_pesquisa")["qtd_videos"].sum().sort_values(ascending=False).index.tolist()
)
media_views_geral = media_ponderada(df, "media_views_por_dia")
media_eng_geral = media_ponderada(df, "media_engajamento_pct")

aba1, aba2, aba3 = st.tabs(["Alcance × engajamento", "Por tema e formato", "Mapa de calor"])

# Dispersão: alcance (views por dia) × engajamento
with aba1:
    st.subheader("Que conteúdo atrai audiência e interação?")
    st.caption(
        "Cada bolha é uma combinação de tema e formato. O tamanho mostra quantos vídeos "
        "a sustentam: bolhas pequenas são pouco confiáveis. As linhas pontilhadas marcam a média geral."
    )
    escala_log = st.checkbox(
        "Escala logarítmica no eixo horizontal (útil quando poucos valores muito altos distorcem o gráfico)"
    )

    dispersao = px.scatter(
        df, x="media_views_por_dia", y="media_engajamento_pct",
        color="formato", size="qtd_videos", size_max=40,
        hover_name="tema_pesquisa", hover_data={"qtd_videos": True},
        log_x=escala_log,
        labels={
            "media_views_por_dia": "Views por dia (média)",
            "media_engajamento_pct": "Engajamento médio (%)",
            "formato": "Formato",
            "qtd_videos": "Vídeos",
        },
    )
    dispersao.add_vline(x=media_views_geral, line_dash="dot", annotation_text="média geral")
    dispersao.add_hline(y=media_eng_geral, line_dash="dot", annotation_text="média geral")
    st.plotly_chart(ajustar(dispersao, altura=480))

    # Resumo por formato (médias ponderadas pela quantidade de vídeos)
    linhas = []
    for formato, grupo in df.groupby("formato"):
        linhas.append({
            "Formato": formato,
            "Vídeos": int(grupo["qtd_videos"].sum()),
            "Views por dia (média)": round(media_ponderada(grupo, "media_views_por_dia"), 1),
            "Engajamento médio (%)": round(media_ponderada(grupo, "media_engajamento_pct"), 2),
        })
    resumo = pd.DataFrame(linhas).sort_values("Vídeos", ascending=False)
    st.markdown("**Resumo por formato**")
    st.dataframe(resumo, hide_index=True)

    melhor_alcance = df.loc[df["media_views_por_dia"].idxmax()]
    melhor_eng = df.loc[df["media_engajamento_pct"].idxmax()]
    st.markdown(
        f"**Leitura:** a combinação com mais views por dia é **{melhor_alcance['tema_pesquisa']}** em "
        f"formato **{melhor_alcance['formato']}** ({numero_br(melhor_alcance['media_views_por_dia'], 1)} "
        f"views por dia, {int(melhor_alcance['qtd_videos'])} vídeos). "
        f"A de maior engajamento é **{melhor_eng['tema_pesquisa']}** em formato **{melhor_eng['formato']}** "
        f"({numero_br(melhor_eng['media_engajamento_pct'], 2)}%, {int(melhor_eng['qtd_videos'])} vídeos)."
    )

# Barras agrupadas: tema × formato
with aba2:
    st.subheader("Como cada formato se sai em cada tema?")
    escolha = st.radio("Métrica", list(METRICAS), horizontal=True, key="metrica_barras")
    coluna, fmt = METRICAS[escolha]

    barras = px.bar(
        df, x="tema_pesquisa", y=coluna, color="formato", barmode="group",
        hover_data={"qtd_videos": True},
        category_orders={"tema_pesquisa": ordem_temas},
        labels={coluna: escolha, "formato": "Formato", "qtd_videos": "Vídeos"},
    )
    # Com poucas barras, os valores cabem acima delas
    if len(df) <= 24:
        barras.update_traces(
            texttemplate="%{y:," + fmt + "}", textposition="outside", cliponaxis=False
        )
    barras.update_xaxes(title=None)
    st.plotly_chart(ajustar(barras, altura=460))
    st.caption("Ao passar o mouse, aparece quantos vídeos sustentam cada barra.")

# Mapa de calor: tema × formato
with aba3:
    st.subheader("Onde estão os melhores resultados?")
    opcoes = {**METRICAS, "Quantidade de vídeos": ("qtd_videos", ".0f")}
    escolha_calor = st.radio("Métrica", list(opcoes), horizontal=True, key="metrica_calor")
    coluna_calor, fmt_calor = opcoes[escolha_calor]

    matriz = (
        df.pivot_table(index="tema_pesquisa", columns="formato", values=coluna_calor, aggfunc="mean")
        .reindex(ordem_temas)
    )
    calor = px.imshow(
        matriz, text_auto=fmt_calor, aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(color=escolha_calor),
        title=f"{escolha_calor} por tema e formato",
    )
    calor.update_xaxes(title=None)
    calor.update_yaxes(title=None)
    st.plotly_chart(ajustar(calor, altura=max(260, 90 + 60 * len(ordem_temas))))
    st.caption(
        "Células em branco são combinações sem vídeos (ou com menos do que o mínimo do filtro). "
        "Veja também o mapa de quantidade de vídeos para saber o quanto confiar em cada cor."
    )

with st.expander("Como ler estes números"):
    st.markdown(
        "- Cada resultado é a **média dos vídeos** de uma combinação de tema e formato; "
        "combinações com poucos vídeos oscilam muito.\n"
        "- **Views por dia** é uma média ao longo do tempo no ar, então vídeos recentes e antigos "
        "não são comparados de forma totalmente justa.\n"
        "- O **engajamento** vem da taxa calculada para cada vídeo na coleta dos dados.\n"
        "- São vídeos públicos do mercado, usados como **referência**. Nenhum canal é identificado.\n"
        "- Os resultados mostram **correlação**: um formato ir bem não prova que ele causa o resultado."
    )