import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

st.title("Google Trends")
st.caption("O que as pessoas buscam sobre intercâmbio · índices de 0 a 100, relativos, e não buscas reais")

pasta_dados = Path(__file__).parent.parent / "dados"

consulta_7 = pd.read_excel(pasta_dados / "consulta_07.xlsx")  # sazonalidade Goiás × Brasil
consulta_8 = pd.read_excel(pasta_dados / "consulta_08.xlsx")  # tendência anual por termo
consulta_9 = pd.read_excel(pasta_dados / "consulta_09.xlsx")  # posição de Goiás por termo


# ---------- Cores e funções de apoio ----------

AZUL = "#3B8FD0"
VERDE = "#2A9D8F"
LARANJA = "#E08A3C"
CINZA = "#8A99A8"

MESES_ABREV = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez",
}
MESES_NOME = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril", 5: "maio", 6: "junho",
    7: "julho", 8: "agosto", 9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}


def numero_br(valor, casas=0):
    """Formata no padrão brasileiro: 3403 -> 3.403 e 22.8 -> 22,8."""
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def ajustar(fig, altura=400):
    """Padrão visual dos gráficos: separadores brasileiros e margens enxutas."""
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=30, t=50, b=10),
        legend_title_text="",
        height=altura,
    )
    return fig


def indice_do_grupo_padrao(opcoes, preferido="Destinos"):
    return opcoes.index(preferido) if preferido in opcoes else 0


aba1, aba2, aba3 = st.tabs(
    ["Sazonalidade", "Tendência por destino e modalidade", "Goiás entre os estados"]
)

# =====================================================================
# Consulta 7: sazonalidade de "intercâmbio" (Goiás × Brasil)
# =====================================================================
c7 = consulta_7.copy()
c7["mes"] = pd.to_numeric(c7["mes"], errors="coerce")
c7 = c7.dropna(subset=["mes"]).sort_values("mes")  # ordem do calendário
c7["mes_nome"] = c7["mes"].astype(int).map(MESES_ABREV)
ordem_meses = c7["mes_nome"].tolist()

longo7 = c7.melt(
    id_vars=["mes", "mes_nome"], value_vars=["interesse_goias", "interesse_brasil"],
    var_name="regiao", value_name="interesse",
)
longo7["regiao"] = longo7["regiao"].map({"interesse_goias": "Goiás", "interesse_brasil": "Brasil"})
CORES_REGIAO = {"Goiás": LARANJA, "Brasil": AZUL}

with aba1:
    st.subheader("Em que meses a busca por “intercâmbio” sobe?")
    st.caption(
        "Cada ponto é a média do interesse naquele mês do ano. Use os meses de pico para planejar "
        "campanhas e feiras. O índice de cada região é relativo ao próprio pico, então compare "
        "**quando** a busca sobe, e não o tamanho do interesse entre Goiás e Brasil."
    )

    visao7 = st.radio("Visualização", ["Linhas", "Barras agrupadas"], horizontal=True, key="visao_sazonalidade")

    if visao7 == "Linhas":
        fig7 = px.line(
            longo7, x="mes_nome", y="interesse", color="regiao", markers=True,
            category_orders={"mes_nome": ordem_meses}, color_discrete_map=CORES_REGIAO,
            labels={"mes_nome": "", "interesse": "Índice de interesse (0 a 100)", "regiao": "Região"},
        )
        goias_valido = c7.dropna(subset=["interesse_goias"])
        if not goias_valido.empty:
            pico = goias_valido.loc[goias_valido["interesse_goias"].idxmax()]
            fig7.add_scatter(
                x=[pico["mes_nome"]], y=[pico["interesse_goias"]], mode="markers",
                marker=dict(size=15, symbol="star", color=LARANJA, line=dict(width=1, color="white")),
                name="Pico em Goiás",
            )
    else:
        fig7 = px.bar(
            longo7, x="mes_nome", y="interesse", color="regiao", barmode="group",
            category_orders={"mes_nome": ordem_meses}, color_discrete_map=CORES_REGIAO,
            labels={"mes_nome": "", "interesse": "Índice de interesse (0 a 100)", "regiao": "Região"},
        )
    st.plotly_chart(ajustar(fig7))

    partes = []
    goias = c7.dropna(subset=["interesse_goias"])
    brasil = c7.dropna(subset=["interesse_brasil"])
    if not goias.empty:
        mes_pico_go = MESES_NOME[int(goias.loc[goias["interesse_goias"].idxmax(), "mes"])]
        mes_vale_go = MESES_NOME[int(goias.loc[goias["interesse_goias"].idxmin(), "mes"])]
        partes.append(
            f"em Goiás, o interesse chega ao pico em **{mes_pico_go}** e é menor em **{mes_vale_go}**"
        )
    if not brasil.empty:
        mes_pico_br = MESES_NOME[int(brasil.loc[brasil["interesse_brasil"].idxmax(), "mes"])]
        partes.append(f"no Brasil, o pico é em **{mes_pico_br}**")
    if partes:
        st.markdown("**Leitura:** " + "; ".join(partes) + ".")

# =====================================================================
# Consulta 8: tendência anual por destino e modalidade
# =====================================================================
c8 = consulta_8.copy()
c8["ano"] = pd.to_numeric(c8["ano"], errors="coerce")
c8 = c8.dropna(subset=["ano"])
c8["ano"] = c8["ano"].astype(int)

with aba2:
    st.subheader("O que está crescendo?")
    grupos8 = sorted(c8["grupo"].dropna().unique().tolist())
    if not grupos8:
        st.info("Não há dados de tendência anual para mostrar.")
    else:
        grupo8 = st.selectbox(
            "Grupo de termos", grupos8,
            index=indice_do_grupo_padrao(grupos8), key="grupo_tendencia",
        )
        sel8 = c8[c8["grupo"] == grupo8].sort_values(["termo", "ano"])

        st.caption(
            "Interesse médio de cada termo no Brasil, por ano. O último ano pode estar incompleto, "
            "o que afeta a média."
        )
        fig8 = px.line(
            sel8, x="ano", y="interesse_brasil", color="termo", markers=True,
            labels={"ano": "", "interesse_brasil": "Índice de interesse no Brasil (0 a 100)", "termo": "Termo"},
        )
        fig8.update_xaxes(dtick=1)
        st.plotly_chart(ajustar(fig8, altura=440))

        # Variação entre o primeiro e o último ano de cada termo
        variacoes = []
        for termo, g in sel8.groupby("termo"):
            g = g.dropna(subset=["interesse_brasil"]).sort_values("ano")
            if len(g) >= 2:
                variacoes.append({
                    "termo": termo,
                    "inicio": int(g["ano"].iloc[0]),
                    "fim": int(g["ano"].iloc[-1]),
                    "variacao": g["interesse_brasil"].iloc[-1] - g["interesse_brasil"].iloc[0],
                })
        if variacoes:
            cresce = max(variacoes, key=lambda v: v["variacao"])
            cai = min(variacoes, key=lambda v: v["variacao"])
            texto = f"**Leitura:** em **{grupo8}**, "
            if cresce["variacao"] > 0:
                texto += (
                    f"o que mais cresceu foi **{cresce['termo']}** "
                    f"(+{numero_br(cresce['variacao'], 1)} pontos entre {cresce['inicio']} e {cresce['fim']})"
                )
            else:
                texto += "nenhum termo cresceu no período"
            if cai["variacao"] < 0:
                texto += (
                    f"; o que mais caiu foi **{cai['termo']}** "
                    f"({numero_br(cai['variacao'], 1)} pontos entre {cai['inicio']} e {cai['fim']})"
                )
            st.markdown(texto + ".")

        # Referência: valor único por termo, mostrado em cartões (não é uma série no tempo)
        referencia = sel8.drop_duplicates("termo")[["termo", "interesse_goias_5anos"]]
        st.markdown("#### Referência: interesse de Goiás nos últimos 5 anos")
        st.caption(
            "Um valor por termo, que compara Goiás com os outros estados. Ele não está na mesma "
            "escala das linhas acima, então serve só como referência."
        )
        linhas_cartoes = [referencia.iloc[i:i + 4] for i in range(0, len(referencia), 4)]
        for bloco in linhas_cartoes:
            colunas = st.columns(4)
            for coluna, (_, linha) in zip(colunas, bloco.iterrows()):
                valor = linha["interesse_goias_5anos"]
                coluna.metric(linha["termo"], "sem dado" if pd.isna(valor) else numero_br(valor, 0))

# =====================================================================
# Consulta 9: posição de Goiás por termo
# =====================================================================
c9 = consulta_9.copy()
c9["diferenca"] = c9["interesse_goias"] - c9["media_ufs"]
c9["situacao"] = c9["diferenca"].apply(
    lambda d: "Acima da média dos estados" if d >= 0 else "Abaixo da média dos estados"
)

with aba3:
    st.subheader("Em quais termos Goiás busca mais do que o resto do país?")
    grupos9 = c9["grupo"].dropna().unique().tolist()
    if not grupos9:
        st.info("Não há dados de posição de Goiás para mostrar.")
    else:
        grupo9 = st.selectbox(
            "Grupo de termos", grupos9,
            index=indice_do_grupo_padrao(grupos9), key="grupo_posicao",
        )
        sel9 = c9[c9["grupo"] == grupo9].copy()
        st.caption(
            "Termos em que Goiás fica acima da média dos estados são candidatos a concentrar "
            "anúncios. O índice de cada termo é relativo, então compare Goiás com a média dos "
            "estados dentro de cada termo, e não um termo com outro."
        )

        # 1) Goiás × média dos estados
        sel9_a = sel9.sort_values("interesse_goias", ascending=False)
        ordem_a = sel9_a["termo"].tolist()
        longo9 = sel9_a.melt(
            id_vars="termo", value_vars=["interesse_goias", "media_ufs"],
            var_name="serie", value_name="indice",
        )
        longo9["serie"] = longo9["serie"].map(
            {"interesse_goias": "Goiás", "media_ufs": "Média dos estados"}
        )
        fig9a = px.bar(
            longo9, x="indice", y="termo", color="serie", barmode="group", orientation="h",
            text="indice", title="Interesse em Goiás × média dos estados",
            color_discrete_map={"Goiás": LARANJA, "Média dos estados": CINZA},
            labels={"indice": "Índice de interesse", "termo": "", "serie": ""},
        )
        fig9a.update_traces(texttemplate="%{text:.1f}", textposition="outside", cliponaxis=False)
        fig9a.update_yaxes(categoryorder="array", categoryarray=ordem_a[::-1])
        st.plotly_chart(ajustar(fig9a, altura=max(320, 90 + 56 * len(ordem_a))))

        # 2) Diferença: acima ou abaixo da média
        sel9_b = sel9.sort_values("diferenca", ascending=False)
        ordem_b = sel9_b["termo"].tolist()
        fig9b = px.bar(
            sel9_b, x="diferenca", y="termo", color="situacao", orientation="h",
            text="diferenca", title="Diferença de Goiás para a média dos estados (em pontos)",
            color_discrete_map={
                "Acima da média dos estados": VERDE,
                "Abaixo da média dos estados": LARANJA,
            },
            labels={"diferenca": "Pontos acima (+) ou abaixo (−) da média", "termo": "", "situacao": ""},
        )
        fig9b.update_traces(texttemplate="%{text:+.1f}", textposition="outside", cliponaxis=False)
        fig9b.add_vline(x=0, line_width=1)
        fig9b.update_yaxes(categoryorder="array", categoryarray=ordem_b[::-1])
        st.plotly_chart(ajustar(fig9b, altura=max(320, 90 + 46 * len(ordem_b))))

        # 3) Tabela com a posição de Goiás
        tabela = sel9.sort_values("ranking_goias_entre_ufs")[
            ["termo", "ranking_goias_entre_ufs", "interesse_goias", "media_ufs", "diferenca"]
        ].copy()
        tabela["ranking_goias_entre_ufs"] = tabela["ranking_goias_entre_ufs"].apply(
            lambda r: "sem dado" if pd.isna(r) else f"{int(r)}º"
        )
        tabela = tabela.rename(columns={
            "termo": "Termo",
            "ranking_goias_entre_ufs": "Posição de Goiás entre os estados",
            "interesse_goias": "Interesse em Goiás",
            "media_ufs": "Média dos estados",
            "diferenca": "Diferença (pontos)",
        }).round(1)
        st.markdown("**Posição de Goiás por termo**")
        st.dataframe(tabela, hide_index=True)

        acima = int((sel9["diferenca"] >= 0).sum())
        destaque = sel9.loc[sel9["diferenca"].idxmax()]
        posicao = destaque["ranking_goias_entre_ufs"]
        trecho_posicao = "" if pd.isna(posicao) else f", em {int(posicao)}º lugar entre os estados"
        st.markdown(
            f"**Leitura:** em **{grupo9}**, Goiás está acima da média dos estados em "
            f"**{acima} de {len(sel9)} termos**. A maior diferença é em **{destaque['termo']}** "
            f"({numero_br(destaque['diferenca'], 1)} pontos acima{trecho_posicao})."
            if destaque["diferenca"] >= 0
            else f"**Leitura:** em **{grupo9}**, Goiás não fica acima da média dos estados em nenhum termo."
        )

with st.expander("Como ler estes números"):
    st.markdown(
        "- O Google Trends mostra **índices de 0 a 100**, relativos ao ponto de maior interesse "
        "de cada busca. Não são quantidades reais de buscas.\n"
        "- Cada termo pode ter uma escala própria. Confirme no script de coleta se os termos foram "
        "coletados juntos ou separados: se foram separados, compare termos entre si com cautela.\n"
        "- A sazonalidade é a **média dos mesmos meses** nos anos coletados.\n"
        "- A comparação com os outros estados mostra **onde há mais interesse**, e não quem vai comprar.\n"
        "- Termos com pouco volume de busca podem não aparecer ou oscilar bastante."
    )
    