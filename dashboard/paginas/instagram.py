import re
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from pathlib import Path

st.title("Instagram")
st.caption("Desempenho do perfil @ninaintercambio · métricas mensais cedidas pela Nina")

pasta_dados = Path(__file__).parent.parent / "dados"

consulta_5 = pd.read_excel(pasta_dados / "consulta_05.xlsx")  # evolução mensal
consulta_6 = pd.read_excel(pasta_dados / "consulta_06.xlsx")  # frequência de postagem × desempenho

AZUL = "#3B8FD0"
VERDE = "#2A9D8F"
LARANJA = "#E08A3C"
CINZA = "#8A99A8"

MESES_PT = {
    "JANEIRO": 1, "FEVEREIRO": 2, "MARCO": 3, "MARÇO": 3, "ABRIL": 4, "MAIO": 5,
    "JUNHO": 6, "JULHO": 7, "AGOSTO": 8, "SETEMBRO": 9, "OUTUBRO": 10,
    "NOVEMBRO": 11, "DEZEMBRO": 12,
}


def numero_br(valor, casas=0):
    """Formata no padrão brasileiro: 3403 -> 3.403 e 22.8 -> 22,8."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def data_do_mes(valor):
    """Entende '2026-10' e 'OUTUBRO/26'. Se não entender, devolve NaT."""
    texto = str(valor).strip()
    try:
        return pd.to_datetime(texto, format="%Y-%m")
    except (ValueError, TypeError):
        pass
    achado = re.match(r"^([A-Za-zÀ-ÿ]+)/(\d{2,4})$", texto)
    if achado:
        mes = MESES_PT.get(achado.group(1).upper())
        ano = int(achado.group(2))
        ano = ano + 2000 if ano < 100 else ano
        if mes:
            return pd.Timestamp(year=ano, month=mes, day=1)
    return pd.NaT


def ajustar(fig, altura=380):
    """Padrão visual dos gráficos: separadores brasileiros e margens enxutas."""
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=30, t=50, b=10),
        legend_title_text="",
        height=altura,
        legend=dict(orientation="h", y=-0.2),
    )
    return fig

c5 = consulta_5.copy()
c5["data"] = c5["mes_ref"].map(data_do_mes)
if c5["data"].notna().all():
    c5 = c5.sort_values("data")  # garante a ordem cronológica
c5 = c5.reset_index(drop=True)
c5["mes"] = [
    d.strftime("%m/%y") if pd.notna(d) else str(m) for d, m in zip(c5["data"], c5["mes_ref"])
]
c5["top3_sim"] = c5["top3"].astype(str).str.upper().str.startswith("SIM")
# ranking_rede é texto ("8º de 28"): extrai só o número da posição
c5["posicao"] = pd.to_numeric(
    c5["ranking_rede"].astype(str).str.extract(r"^(\d+)")[0], errors="coerce"
)

if c5.empty:
    st.warning("Não há dados mensais do Instagram para mostrar.")
    st.stop()

aba1, aba2, aba3 = st.tabs(["Evolução mensal", "Ranking na rede", "Frequência de postagem"])

# Consulta 5: evolução mensal
with aba1:
    st.subheader("Como o desempenho do Instagram evoluiu mês a mês?")
    st.caption(
        f"Base: {len(c5)} meses, de {c5.iloc[0]['mes']} a {c5.iloc[-1]['mes']}. "
        "Os números oscilam bastante de um mês para o outro: olhe a tendência, e não um mês isolado."
    )

    # 1) Interações por post, com destaque nos meses de Top 3
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=c5["mes"], y=c5["interacoes_por_post"], mode="lines+markers",
        name="Interações por post", line=dict(color=AZUL), marker=dict(size=6),
        hovertemplate="%{y:,.1f} interações por post<extra></extra>",
    ))
    top = c5[c5["top3_sim"]]
    fig1.add_trace(go.Scatter(
        x=top["mes"], y=top["interacoes_por_post"], mode="markers",
        name="Mês no Top 3 da rede",
        marker=dict(size=13, color=LARANJA, line=dict(width=1, color="white")),
        hovertemplate="%{y:,.1f} interações por post (Top 3)<extra></extra>",
    ))
    fig1.update_xaxes(type="category", title=None)
    fig1.update_yaxes(title="Interações por post")
    fig1.update_layout(title="Interações por post por mês")
    st.plotly_chart(ajustar(fig1))

    # 2) Posts (barras) e interações por post (linha), em dois eixos
    st.caption(
        "No gráfico abaixo há dois eixos: as barras (posts no mês) usam o eixo da esquerda "
        "e a linha (interações por post) usa o da direita."
    )
    fig2 = make_subplots(specs=[[{"secondary_y": True}]])
    fig2.add_trace(
        go.Bar(x=c5["mes"], y=c5["posts"], name="Posts no mês", marker_color=CINZA),
        secondary_y=False,
    )
    fig2.add_trace(
        go.Scatter(
            x=c5["mes"], y=c5["interacoes_por_post"], name="Interações por post",
            mode="lines+markers", line=dict(color=LARANJA),
        ),
        secondary_y=True,
    )
    fig2.update_yaxes(title_text="Posts no mês", secondary_y=False)
    fig2.update_yaxes(title_text="Interações por post", secondary_y=True, showgrid=False)
    fig2.update_xaxes(type="category", title=None)
    fig2.update_layout(title="Quantidade de posts × interações por post")
    st.plotly_chart(ajustar(fig2))

    # 3) Visualizações por post
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=c5["mes"], y=c5["visualizacoes_por_post"], mode="lines+markers",
        name="Visualizações por post", line=dict(color=VERDE), connectgaps=False,
        hovertemplate="%{y:,.1f} visualizações por post<extra></extra>",
    ))
    fig3.update_xaxes(type="category", title=None)
    fig3.update_yaxes(title="Visualizações por post")
    fig3.update_layout(title="Visualizações por post por mês")
    st.plotly_chart(ajustar(fig3))

    meses_top3 = int(c5["top3_sim"].sum())
    melhor = c5.loc[c5["interacoes_por_post"].idxmax()]
    st.markdown(
        f"**Leitura:** a unidade ficou no Top 3 da rede em **{meses_top3} de {len(c5)} meses**. "
        f"O melhor mês em interações por post foi **{melhor['mes']}** "
        f"({numero_br(melhor['interacoes_por_post'], 1)})."
    )

# Ranking na rede
with aba2:
    st.subheader("Como a unidade se posiciona entre as unidades da rede?")
    st.caption(
        "A posição compara a unidade Goiânia com outras unidades da rede TravelMate, "
        "e não com concorrentes. Ela é relativa: muda também quando as outras unidades "
        "melhoram ou quando o número de unidades varia."
    )

    rank = c5.dropna(subset=["posicao"])
    if rank.empty:
        st.info("Não foi possível ler a posição no ranking.")
    else:
        pior_posicao = int(rank["posicao"].max())
        fig4 = go.Figure()
        fig4.add_hrect(
            y0=0.5, y1=3.5, fillcolor=VERDE, opacity=0.15, line_width=0,
            annotation_text="Top 3", annotation_position="top left",
        )
        fig4.add_trace(go.Scatter(
            x=rank["mes"], y=rank["posicao"], mode="lines+markers",
            name="Posição na rede", line=dict(color=AZUL), marker=dict(size=8),
            hovertext=rank["ranking_rede"], hovertemplate="%{hovertext}<extra></extra>",
        ))
        # Eixo invertido: 1º lugar no topo
        fig4.update_yaxes(range=[pior_posicao + 1, 0], title="Posição (1º no topo)")
        fig4.update_xaxes(type="category", title=None)
        fig4.update_layout(title="Posição da unidade no ranking mensal da rede", showlegend=False)
        st.plotly_chart(ajustar(fig4))

        melhor_pos = rank.loc[rank["posicao"].idxmin()]
        pior_pos = rank.loc[rank["posicao"].idxmax()]
        st.markdown(
            f"**Leitura:** a melhor posição foi **{melhor_pos['ranking_rede']}** em {melhor_pos['mes']} "
            f"e a pior foi **{pior_pos['ranking_rede']}** em {pior_pos['mes']}."
        )

# Consulta 6: frequência de postagem × desempenho
with aba3:
    st.subheader("Postar mais compensa?")
    st.warning(
        "Atenção: a comparação tem só dois grupos de meses, e os resultados variam muito de mês para mês. "
        "Qualquer conclusão é fraca e não prova que postar mais causa mais interação."
    )

    c6 = consulta_6.copy()
    # "menos de 20 posts" à esquerda e "20+ posts" à direita
    c6["_ordem"] = c6["faixa_frequencia"].astype(str).str.startswith("20").astype(int)
    c6 = c6.sort_values("_ordem").reset_index(drop=True)

    colunas = st.columns(len(c6))
    for coluna, (_, linha) in zip(colunas, c6.iterrows()):
        with coluna:
            st.markdown(f"**{linha['faixa_frequencia']}**")
            st.caption(f"{int(linha['meses'])} meses neste grupo")
            st.metric("Interações por post (média)", numero_br(linha["media_interacoes_por_post"], 1))
            st.metric("Posição média no ranking", f"{numero_br(linha['media_posicao_ranking'], 1)}º")
            st.metric("Meses no Top 3", f"{int(linha['meses_no_top3'])} de {int(linha['meses'])}")
            if pd.isna(linha["media_interesse_busca_goias"]):
                st.metric("Interesse de busca em Goiás (média)", "sem dado")
            else:
                st.metric(
                    "Interesse de busca em Goiás (média)",
                    numero_br(linha["media_interesse_busca_goias"], 1),
                    help="Índice do Google Trends de 0 a 100, relativo. Não é o número real de buscas.",
                )

    if len(c6) == 2:
        menos, mais = c6.iloc[0], c6.iloc[1]
        diferenca = mais["media_interacoes_por_post"] - menos["media_interacoes_por_post"]
        sentido = "mais" if diferenca >= 0 else "menos"
        st.markdown(
            f"**Leitura:** nos meses do grupo **{mais['faixa_frequencia']}**, a média foi de "
            f"{numero_br(mais['media_interacoes_por_post'], 1)} interações por post, contra "
            f"{numero_br(menos['media_interacoes_por_post'], 1)} em **{menos['faixa_frequencia']}** "
            f"({numero_br(abs(diferenca), 1)} {sentido}). "
            "Essa diferença também pode vir de posts específicos ou da época do ano."
        )