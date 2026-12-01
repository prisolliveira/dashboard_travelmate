"""
Tratamento da planilha interna de métricas do Instagram enviada pela TravelMate Goiânia.

A planilha é MENSAL (jul/25 a out/26): por mês traz posts, visualizações, curtidas,
comentários, compartilhamentos, reposts, total de interações e a posição da unidade
de Goiânia no ranking de engajamento da rede TravelMate. Não há dados por post nem
dados pessoais (LGPD ok).

Fonte principal: aba "RESUMO GOIÂNIA" (conferida contra as abas mensais: os totais batem).

Saída (';' + UTF-8, pronta para o Hive):
    data/processed/instagram_metricas_mensais.csv

Uso:  .venv\\Scripts\\python.exe src\\02_tratamento_instagram.py
"""
import os
import re
import sys
import unicodedata

import pandas as pd

RAW_FILE = "data/raw/metricas_instagram_travelmate.xlsx"
OUTPUT_FILE = "data/processed/instagram_metricas_mensais.csv"

MESES = {"JANEIRO": 1, "FEVEREIRO": 2, "MARCO": 3, "ABRIL": 4, "MAIO": 5, "JUNHO": 6,
         "JULHO": 7, "AGOSTO": 8, "SETEMBRO": 9, "OUTUBRO": 10, "NOVEMBRO": 11, "DEZEMBRO": 12}


def sem_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(texto))
                   if unicodedata.category(c) != "Mn")


def limpar_texto(texto) -> str:
    if not isinstance(texto, str):
        return ""
    texto = re.sub(r"[\r\n\t]+", " ", texto).replace(";", ",")
    texto = texto.replace('"', "'")  # Hive (TEXTFILE) não entende aspas escapadas do CSV
    return re.sub(r"\s+", " ", texto).strip()


def inteiro(valor):
    """Número inteiro ou None ('—', vazio). Vira NULL no Hive."""
    n = pd.to_numeric(valor, errors="coerce")
    return None if pd.isna(n) else int(n)


def processar():
    if not os.path.exists(RAW_FILE):
        sys.exit(f"Arquivo {RAW_FILE} não encontrado.")

    xls = pd.ExcelFile(RAW_FILE)
    aba_resumo = next(s for s in xls.sheet_names if sem_acentos(s).upper().startswith("RESUMO"))
    df = pd.read_excel(xls, aba_resumo, header=1)
    df.columns = [sem_acentos(c).strip().lower().replace(" ", "_") for c in df.columns]

    registros = []
    for _, r in df.iterrows():
        m = re.fullmatch(r"([A-ZÇ]+)/(\d{2})", sem_acentos(r.get("mes", "")).strip().upper())
        if not m:  # linhas de legenda/rodapé
            continue
        mes, ano = MESES[m.group(1)], 2000 + int(m.group(2))

        posts = inteiro(r["posts"])
        if not posts:  # mês sem dados preenchidos
            continue
        views = inteiro(r["visualizacoes"])
        if views == 0:  # ex.: abr/26 veio 0 com 14 posts -> dado ausente, não zero real
            views = None
        total = inteiro(r["total_interacoes"])

        pos = re.match(r"(\d+)\D+de\s*(\d+)", sem_acentos(r["posicao_no_ranking"]))
        registros.append({
            "mes_ref": f"{ano}-{mes:02d}",
            "ano": ano,
            "mes": mes,
            "posts": posts,
            "visualizacoes": views,
            "curtidas": inteiro(r["curtidas"]),
            "comentarios": inteiro(r["comentarios"]),
            "compartilhamentos": inteiro(r["compartilhamentos"]),
            "reposts": inteiro(r["repost"]),  # não existia em jul/25 e ago/25
            "total_interacoes": total,
            "interacoes_por_post": round(total / posts, 1),
            "visualizacoes_por_post": round(views / posts, 1) if views else None,
            "posicao_ranking_rede": int(pos.group(1)) if pos else None,
            "unidades_na_rede": int(pos.group(2)) if pos else None,
            "top3_rede": 1 if sem_acentos(r["destaque_do_mes_(top_3)"]).upper().startswith("SIM") else 0,
            "observacao": limpar_texto(r.get("observacoes")),
        })

    out = pd.DataFrame(registros).sort_values("mes_ref")
    # Inteiros com ausentes: Int64 grava vazio (NULL no Hive) em vez de "nan"/"12.0"
    for c in out.columns:
        if c not in ("mes_ref", "observacao", "interacoes_por_post", "visualizacoes_por_post"):
            out[c] = out[c].astype("Int64")
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    out.to_csv(OUTPUT_FILE, sep=";", index=False, encoding="utf-8")
    print(f"-> {len(out)} meses ({out.mes_ref.min()} a {out.mes_ref.max()}) em {OUTPUT_FILE}")


if __name__ == "__main__":
    processar()
