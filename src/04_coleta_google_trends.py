"""
Coleta de interesse de busca (Google Trends) sobre intercâmbio em Goiás.
Dados agregados e públicos: não há dado pessoal (LGPD ok).

Saídas (';' + UTF-8, prontas para o Hive):
  data/processed/trends_interesse_tempo.csv    -> série semanal 5 anos, GO e Brasil
  data/processed/trends_interesse_uf.csv       -> interesse por estado (Goiás x demais UFs)

Obs.: o recorte por cidade de Goiás volta zerado na API não-oficial do Trends;
por isso usamos o recorte por UF, consultando um termo por vez (com vários termos
o Trends divide os 100 pontos entre eles e o ranking de estados fica distorcido).

Uso:  .venv\\Scripts\\python.exe src\\04_coleta_google_trends.py
"""
import os
import time
import random
from datetime import datetime

import pandas as pd
from pytrends.request import TrendReq

OUTPUT_DIR = "data/processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

TIMEFRAME = "today 5-y"
REGIOES = {"BR-GO": "Goias", "BR": "Brasil"}

# Em Goiás só o termo amplo tem volume semanal no Trends; destinos, modalidades e marcas
# vêm 100% zerados mesmo consultados sozinhos (testado em 26/11/2026). Guardamos só ele
# na série de Goiás; o recorte estadual dos demais termos fica em trends_interesse_uf.csv.
TERMOS_COM_VOLUME_GO = {"intercâmbio"}

# Máximo de 5 termos por grupo; os grupos casam com as consultas HiveQL do projeto
GRUPOS = {
    "Interesse Geral": ["intercâmbio", "agência de intercâmbio", "intercâmbio barato",
                        "intercâmbio gratuito", "morar fora"],
    "Destinos": ["intercâmbio irlanda", "intercâmbio canadá", "intercâmbio austrália",
                 "intercâmbio malta", "intercâmbio estados unidos"],
    "Modalidades": ["work and travel", "au pair", "high school intercâmbio",
                    "estudar e trabalhar no exterior", "curso de inglês no exterior"],
    "Marcas": ["travelmate", "stb intercâmbio", "ci intercâmbio",
               "experimento intercâmbio", "world study"],
}


def pausa():
    time.sleep(random.uniform(8, 15))  # Trends bloqueia (429) com chamadas seguidas


def com_retentativa(func, tentativas=4):
    for n in range(1, tentativas + 1):
        try:
            return func()
        except Exception as e:  # pytrends lança ResponseError/TooManyRequests genéricos
            espera = 60 * n
            print(f"    falha ({e.__class__.__name__}); aguardando {espera}s [{n}/{tentativas}]")
            time.sleep(espera)
    return None


def coletar():
    pytrends = TrendReq(hl="pt-BR", tz=180)
    data_coleta = datetime.now().strftime("%Y-%m-%d")
    serie, ufs = [], []

    for grupo, termos in GRUPOS.items():
        for geo, nome_regiao in REGIOES.items():
            print(f"[{grupo}] série temporal em {nome_regiao}...")

            def tempo():
                pytrends.build_payload(termos, timeframe=TIMEFRAME, geo=geo)
                return pytrends.interest_over_time()

            df = com_retentativa(tempo)
            if df is not None and not df.empty:
                df = df.drop(columns=["isPartial"], errors="ignore").reset_index()
                longo = df.melt(id_vars="date", var_name="termo", value_name="interesse")
                for r in longo.itertuples(index=False):
                    if geo == "BR-GO" and r.termo not in TERMOS_COM_VOLUME_GO:
                        continue
                    serie.append({
                        "grupo": grupo, "termo": r.termo, "regiao": nome_regiao,
                        "semana": r.date.strftime("%Y-%m-%d"), "ano": r.date.year,
                        "mes": r.date.month, "interesse": int(r.interesse),
                        "data_coleta": data_coleta,
                    })
            pausa()

        for termo in termos:
            print(f"[{grupo}] interesse por UF: {termo}...")

            def por_uf():
                pytrends.build_payload([termo], timeframe=TIMEFRAME, geo="BR")
                return pytrends.interest_by_region(resolution="REGION", inc_low_vol=True,
                                                   inc_geo_code=True)

            df = com_retentativa(por_uf)
            if df is not None and not df.empty:
                df = df.reset_index()
                for r in df.itertuples(index=False):
                    interesse = int(r[2])  # colunas: geoName, geoCode, <termo>
                    ufs.append({"grupo": grupo, "termo": termo, "uf": r.geoName,
                                "codigo_uf": str(r.geoCode).replace("BR-", ""),
                                "interesse": interesse, "data_coleta": data_coleta})
            pausa()

    p1 = os.path.join(OUTPUT_DIR, "trends_interesse_tempo.csv")
    p2 = os.path.join(OUTPUT_DIR, "trends_interesse_uf.csv")
    pd.DataFrame(serie).to_csv(p1, sep=";", index=False, encoding="utf-8")
    pd.DataFrame(ufs).to_csv(p2, sep=";", index=False, encoding="utf-8")
    print(f"\n-> {len(serie)} linhas em {p1}\n-> {len(ufs)} linhas em {p2}")


if __name__ == "__main__":
    coletar()
