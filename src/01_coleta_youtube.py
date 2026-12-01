import os
from dotenv import load_dotenv

load_dotenv()  # lê YOUTUBE_API_KEY / INSTAGRAM_USER do arquivo .env na raiz
import re
import hashlib
import pandas as pd
from datetime import datetime
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ==============================================================================
# CONFIGURAÇÕES
# ==============================================================================
API_KEY = os.getenv("YOUTUBE_API_KEY")  # Defina a variável de ambiente; nunca versionar a chave
if not API_KEY:
    raise SystemExit("Defina a variável de ambiente YOUTUBE_API_KEY antes de executar.")
OUTPUT_DIR = "data/processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Termos alinhados às dores e produtos
QUERIES_BUSCA = [
    # Destinos principais
    "intercambio irlanda vale a pena custos",
    "intercambio australia estudar e trabalhar",
    "intercambio canada vale a pena",
    "intercambio malta ingles vale a pena",
    # Modalidades citadas pela Nina
    "work and travel estados unidos universitario",
    "high school intercambio ensino medio",
    "au pair estados unidos vale a pena",
    # Medos, objeções e desinformação (dores da empresa)
    "intercambio sem saber ingles verdade",
    "medo de fazer intercambio sozinho",
    "quanto custa fazer intercambio 2026",
    "visto de estudante negado motivos",
    "perrengues intercambio arrependimento"
]

MAX_VIDEOS_POR_QUERY = 10
MAX_COMENTARIOS_POR_VIDEO = 100

# ==============================================================================
# FUNÇÕES AUXILIARES (LGPD E LIMPEZA PARA HIVE)
# ==============================================================================
def anonimizar_autor(nome_autor: str) -> str:
    """Gera um identificador único irreversível (Hash SHA-256) atendendo à LGPD."""
    if not nome_autor:
        return "anonimo"
    return hashlib.sha256(nome_autor.encode("utf-8")).hexdigest()[:16]

def limpar_texto_para_hive(texto: str) -> str:
    """Remove quebras de linha, tabs e delimitadores para evitar quebra de colunas no Hive."""
    if not isinstance(texto, str):
        return ""
    texto = re.sub(r"[\r\n\t]+", " ", texto)  # Remove enters e tabs
    texto = texto.replace(";", ",")            # Evita conflito com delimitador CSV
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto

def classificar_categoria_tema(query: str) -> str:
    """Agrupa a busca em macro-temas para facilitar consultas HiveQL."""
    q = query.lower()
    if "irlanda" in q:
        return "Destino: Irlanda"
    elif "australia" in q:
        return "Destino: Australia"
    elif "canada" in q:
        return "Destino: Canada"
    elif "work and travel" in q:
        return "Modalidade: Work & Travel EUA"
    elif "high school" in q:
        return "Modalidade: High School"
    else:
        return "Duvidas, Medos e Mitos"

# ==============================================================================
# PIPELINE DE COLETA
# ==============================================================================
def coletar_dados_youtube():
    youtube = build("youtube", "v3", developerKey=API_KEY)
    registros = []
    videos_processados = set()

    print("Iniciando coleta de dados públicos no YouTube...")

    for query in QUERIES_BUSCA:
        print(f"Buscando vídeos para: '{query}'")
        try:
            search_response = youtube.search().list(
                q=query,
                part="id,snippet",
                type="video",
                relevanceLanguage="pt",
                regionCode="BR",
                maxResults=MAX_VIDEOS_POR_QUERY
            ).execute()
        except HttpError as e:
            print(f"Erro na busca '{query}': {e}")
            continue

        for item in search_response.get("items", []):
            video_id = item["id"]["videoId"]
            if video_id in videos_processados:
                continue
            videos_processados.add(video_id)

            video_titulo = limpar_texto_para_hive(item["snippet"]["title"])
            tema = classificar_categoria_tema(query)

            try:
                comments_response = youtube.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    maxResults=MAX_COMENTARIOS_POR_VIDEO,
                    textFormat="plainText",
                    order="relevance"
                ).execute()

                for comment_item in comments_response.get("items", []):
                    snippet = comment_item["snippet"]["topLevelComment"]["snippet"]
                    texto_limpo = limpar_texto_para_hive(snippet.get("textDisplay", ""))

                    # Ignora comentários vazios ou muito curtos (ex: apenas emojis/risadas)
                    if len(texto_limpo) < 10:
                        continue

                    registros.append({
                        "id_comentario": comment_item["id"],
                        "tema_pesquisa": tema,
                        "termo_busca": query,
                        "video_id": video_id,
                        "video_titulo": video_titulo,
                        "autor_hash_lgpd": anonimizar_autor(snippet.get("authorDisplayName", "")),
                        "texto_comentario": texto_limpo,
                        "curtidas_comentario": int(snippet.get("likeCount", 0)),
                        "data_publicacao": snippet.get("publishedAt", "")[:10],
                        "data_coleta": datetime.now().strftime("%Y-%m-%d")
                    })

            except HttpError as e:
                # Alguns vídeos possuem comentários desativados pelo criador
                print(f"  -> Comentários indisponíveis para o vídeo {video_id}: {e.resp.status}")

    df = pd.DataFrame(registros)
    output_path = os.path.join(OUTPUT_DIR, "youtube_comentarios_intercambio.csv")
    
    # Salva usando ';' como delimitador e UTF-8 para compatibilidade direta com Apache Hive
    df.to_csv(output_path, sep=";", index=False, encoding="utf-8")
    print(f"\nColeta concluída! Total de {len(df)} comentários salvos em: {output_path}")

if __name__ == "__main__":
    coletar_dados_youtube()