"""
Coleta de METADADOS DE VÍDEOS do YouTube sobre intercâmbio (views, likes, comentários,
duração, canal) — complementa os 3.404 comentários de 01_coleta_youtube.py.
Inclui buscas locais (Goiânia/Goiás) e de concorrentes para benchmarking.

Uso (PowerShell):
    $env:YOUTUBE_API_KEY = "sua_chave"
    .venv\\Scripts\\python.exe src\\05_coleta_youtube_videos.py

Custo de cota: ~100 unidades por busca + 1 por lote de 50 vídeos (limite diário 10.000).
"""
import os
from dotenv import load_dotenv

load_dotenv()  # lê YOUTUBE_API_KEY / INSTAGRAM_USER do arquivo .env na raiz
import re
from datetime import datetime, timezone

import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

API_KEY = os.getenv("YOUTUBE_API_KEY")
if not API_KEY:
    raise SystemExit("Defina a variável de ambiente YOUTUBE_API_KEY antes de executar.")

OUTPUT_DIR = "data/processed"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "youtube_videos_intercambio.csv")
os.makedirs(OUTPUT_DIR, exist_ok=True)
MAX_VIDEOS_POR_QUERY = 50

# (termo, tema) — temas iguais aos de 01_coleta_youtube.py + recortes local e concorrência
QUERIES = [
    ("intercambio irlanda vale a pena custos", "Destino: Irlanda"),
    ("intercambio australia estudar e trabalhar", "Destino: Australia"),
    ("intercambio canada vale a pena", "Destino: Canada"),
    ("intercambio malta ingles vale a pena", "Destino: Malta"),
    ("work and travel estados unidos universitario", "Modalidade: Work & Travel EUA"),
    ("high school intercambio ensino medio", "Modalidade: High School"),
    ("au pair estados unidos vale a pena", "Modalidade: Au Pair"),
    ("intercambio sem saber ingles verdade", "Duvidas, Medos e Mitos"),
    ("quanto custa fazer intercambio", "Duvidas, Medos e Mitos"),
    ("visto de estudante negado motivos", "Duvidas, Medos e Mitos"),
    ("intercambio goiania", "Local: Goiania/GO"),
    ("intercambio goias estudante", "Local: Goiania/GO"),
    ("travelmate intercambio", "Concorrencia/Marca"),
    ("agencia de intercambio qual escolher", "Concorrencia/Marca"),
]


def limpar(texto: str) -> str:
    if not isinstance(texto, str):
        return ""
    texto = re.sub(r"[\r\n\t]+", " ", texto).replace(";", ",")
    return re.sub(r"\s+", " ", texto).strip()


def duracao_segundos(iso: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def coletar():
    yt = build("youtube", "v3", developerKey=API_KEY)
    hoje = datetime.now(timezone.utc)
    ids_tema = {}  # video_id -> (tema, termo) da primeira busca que o encontrou

    for termo, tema in QUERIES:
        print(f"Buscando: '{termo}'")
        try:
            resp = yt.search().list(q=termo, part="id", type="video", relevanceLanguage="pt",
                                    regionCode="BR", maxResults=MAX_VIDEOS_POR_QUERY).execute()
        except HttpError as e:
            print(f"  erro: {e.resp.status}")
            continue
        for item in resp.get("items", []):
            ids_tema.setdefault(item["id"]["videoId"], (tema, termo))

    registros, ids = [], list(ids_tema)
    for i in range(0, len(ids), 50):
        lote = ids[i:i + 50]
        resp = yt.videos().list(part="snippet,statistics,contentDetails",
                                id=",".join(lote)).execute()
        for v in resp.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            publicado = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            views = int(st.get("viewCount", 0))
            likes = int(st.get("likeCount", 0))
            coments = int(st.get("commentCount", 0))
            dur = duracao_segundos(v["contentDetails"].get("duration"))
            tema, termo = ids_tema[v["id"]]
            registros.append({
                "video_id": v["id"],
                "tema_pesquisa": tema,
                "termo_busca": termo,
                "titulo": limpar(sn.get("title")),
                "canal": limpar(sn.get("channelTitle")),  # canais são públicos/empresariais
                "data_publicacao": publicado.strftime("%Y-%m-%d"),
                "ano_publicacao": publicado.year,
                "dias_no_ar": max((hoje - publicado).days, 1),
                "duracao_seg": dur,
                "formato": "Shorts" if 0 < dur <= 60 else "Video",
                "visualizacoes": views,
                "curtidas": likes,
                "comentarios": coments,
                "taxa_engajamento_pct": round((likes + coments) / views * 100, 3) if views else 0.0,
                "data_coleta": hoje.strftime("%Y-%m-%d"),
            })

    df = pd.DataFrame(registros)
    df.to_csv(OUTPUT_FILE, sep=";", index=False, encoding="utf-8")
    print(f"\n-> {len(df)} vídeos salvos em {OUTPUT_FILE}")


if __name__ == "__main__":
    coletar()
