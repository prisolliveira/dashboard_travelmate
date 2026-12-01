"""
Coleta de metadados públicos do perfil

Modos de execução (mutuamente exclusivos):

    --anonimo   Não usa login, sessão, cookies nem INSTAGRAM_USER.
                Acessa apenas o endpoint público web_profile_info, que devolve
                os ~12 posts mais recentes embutidos no nó do perfil.
                Não coleta comentários.

    --cookies   Carrega cookies exportados do navegador (Cookie-Editor -> JSON).
                Método mais confiável para listar posts antigos e comentários.
                Requer INSTAGRAM_USER definido (apenas para nomear a sessão).

    --login     Login interativo do instaloader (senha/2FA no terminal).
                Último recurso; mais detectável pelo Instagram.

Uso (PowerShell, na raiz do projeto):

    # Modo anônimo (sem credenciais)
    .venv\\Scripts\\python.exe src\\03_coleta_instagram_perfil.py --anonimo

    # Modo cookies (recomendado para volume maior)
    $env:INSTAGRAM_USER = "estilus.digital"
    .venv\\Scripts\\python.exe src\\03_coleta_instagram_perfil.py --cookies cookies/instagram_cookies.json --max-posts 60

    # Modo login interativo (uma única vez, cria sessão salva)
    $env:INSTAGRAM_USER = "estilus.digital"
    .venv\\Scripts\\python.exe src\\03_coleta_instagram_perfil.py --login
"""
import os
from dotenv import load_dotenv

load_dotenv()  # lê YOUTUBE_API_KEY / INSTAGRAM_USER do arquivo .env na raiz
import re
import sys
import json
import time
import random
import hashlib
import argparse
import unicodedata
from datetime import datetime, timedelta, timezone

import pandas as pd
import instaloader
from instaloader.exceptions import (
    ConnectionException,
    LoginRequiredException,
    TooManyRequestsException,
    BadResponseException,
)

# ==============================================================================
# CONFIGURAÇÕES
# ==============================================================================
PERFIL_ALVO = "ninaintercambio"  # Perfil da TravelMate Goiânia
OUTPUT_DIR = "data/processed"
PATH_POSTS = os.path.join(OUTPUT_DIR, "instagram_posts_ninaintercambio.csv")
PATH_COMENTARIOS = os.path.join(OUTPUT_DIR, "instagram_comentarios_ninaintercambio.csv")
FUSO_GOIANIA = timezone(timedelta(hours=-3))  # Brasília, sem horário de verão
DIAS_SEMANA = ["Segunda", "Terca", "Quarta", "Quinta", "Sexta", "Sabado", "Domingo"]

# User-Agent de navegador real — o padrão do instaloader é facilmente detectado.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)

# Delays (segundos). Aumentados para reduzir risco de 429.
DELAY_POST_MIN, DELAY_POST_MAX = 12, 25
DELAY_COMENTARIO_MIN, DELAY_COMENTARIO_MAX = 3, 7

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==============================================================================
# FUNÇÕES AUXILIARES (LGPD E LIMPEZA PARA HIVE)
# ==============================================================================
def anonimizar_usuario(username: str) -> str:
    """Anonimiza o @ de quem comentou usando Hash SHA-256 (LGPD)."""
    if not username:
        return "anonimo"
    return hashlib.sha256(username.encode("utf-8")).hexdigest()[:16]


def limpar_texto_para_hive(texto: str) -> str:
    """Remove quebras de linha, tabs e ponto-e-vírgula para não quebrar colunas no Hive."""
    if not isinstance(texto, str):
        return ""
    texto = re.sub(r"[\r\n\t]+", " ", texto)
    texto = texto.replace(";", ",")
    return re.sub(r"\s+", " ", texto).strip()


def sem_acentos(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower())
        if unicodedata.category(c) != "Mn"
    )


def classificar_pilar_conteudo(legenda: str) -> str:
    """Classifica o post nos pilares estratégicos mencionados por Nina e Gabi."""
    l = sem_acentos(legenda)
    if any(p in l for p in ["cliente", "embarque", "embarcou", "realizando", "sonho",
                            "depoimento", "relato", "chegou"]):
        return "Prova Social (Clientes Reais)"
    if any(p in l for p in ["dica", "mito", "verdade", "como funciona", "visto",
                            "quanto custa", "requisito", "precisa"]):
        return "Conteudo Educativo"
    if any(p in l for p in ["feira", "work", "high school", "au pair", "promocao", "vagas",
                            "irlanda", "canada", "australia", "malta"]):
        return "Programas e Destinos"
    return "Institucional / Branding"


def tipo_da_midia(post: "instaloader.Post") -> str:
    if post.typename == "GraphSidecar":
        return "Carrossel"
    if post.is_video:
        return "Video/Reels"
    return "Imagem"


def salvar_csvs(posts: list, comentarios: list) -> None:
    """Grava os CSVs (';' + UTF-8) — chamado a cada post para não perder coleta parcial."""
    pd.DataFrame(posts).to_csv(PATH_POSTS, sep=";", index=False, encoding="utf-8")
    pd.DataFrame(comentarios).to_csv(PATH_COMENTARIOS, sep=";", index=False, encoding="utf-8")


# ==============================================================================
# AUTENTICAÇÃO (usada apenas nos modos --cookies e --login)
# ==============================================================================
def _sessao_valida(L: instaloader.Instaloader) -> bool:
    """Verifica se a sessão carregada tem sessionid não-vazio (sessões inválidas
    fazem o Instagram tratar as requisições como anônimas e bloquear)."""
    try:
        sessionid = L.context._session.cookies.get("sessionid", "")
        return bool(sessionid and len(sessionid) > 10)
    except Exception:
        return False


def carregar_cookies_json(L: instaloader.Instaloader, caminho: str) -> bool:
    """Carrega cookies exportados do navegador (Cookie-Editor -> JSON).

    Aceita dois formatos comuns:
      - lista de objetos: [{"name": "...", "value": "...", "domain": "..."}, ...]
      - dicionário simples: {"sessionid": "...", "csrftoken": "...", ...}
    """
    if not os.path.exists(caminho):
        print(f"  arquivo de cookies não encontrado: {caminho}")
        return False
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
    except Exception as e:
        print(f"  falha ao ler cookies: {e}")
        return False

    if isinstance(dados, dict):
        cookies = [{"name": k, "value": v, "domain": ".instagram.com"} for k, v in dados.items()]
    elif isinstance(dados, list):
        cookies = dados
    else:
        print("  formato de cookies não reconhecido.")
        return False

    for c in cookies:
        nome = c.get("name")
        valor = c.get("value")
        if not nome or valor is None:
            continue
        L.context._session.cookies.set(
            nome, valor, domain=c.get("domain", ".instagram.com"), path=c.get("path", "/")
        )
    if _sessao_valida(L):
        print("  cookies do navegador carregados (sessionid válido).")
        return True
    print("  cookies carregados, mas sessionid ausente/inválido.")
    return False


def autenticar(L: instaloader.Instaloader, usuario: str, forcar_login: bool,
               cookies_path: str | None) -> None:
    """Ordem: cookies do navegador -> sessão salva -> login interativo (se --login)."""
    if cookies_path:
        if carregar_cookies_json(L, cookies_path):
            return
        print("  seguindo para o próximo método de autenticação...")

    if forcar_login:
        print(f"Login interativo como @{usuario} (senha/2FA solicitados no terminal)...")
        L.context.quiet = False  # em modo quiet o instaloader não pede senha/2FA
        L.interactive_login(usuario)
        L.context.quiet = True
        L.save_session_to_file()
        print("Sessão salva. Nas próximas execuções não é preciso usar --login.")
        return

    try:
        L.load_session_from_file(usuario)
        if _sessao_valida(L):
            print(f"Sessão de @{usuario} carregada e válida.")
            return
        print(f"  sessão de @{usuario} carregada, mas sessionid inválido/expirado.")
        sys.exit(
            "Sessão inválida. Exporte cookies do navegador e rode com "
            "--cookies cookies/instagram_cookies.json, ou rode com --login."
        )
    except FileNotFoundError:
        sys.exit(
            f"Sessão de @{usuario} não encontrada. Rode com --cookies <arquivo.json> "
            "ou com --login para criá-la."
        )


# ==============================================================================
# ACESSO AO PERFIL
# ==============================================================================
def carregar_perfil(L: instaloader.Instaloader, anonimo: bool = False) -> "instaloader.Profile":
    """Carrega o perfil alvo.

    No modo anônimo, usa APENAS o endpoint público web_profile_info (o GraphQL
    via Profile.from_username exige login e retorna 401 sem sessão).
    """
    if not anonimo:
        try:
            profile = instaloader.Profile.from_username(L.context, PERFIL_ALVO)
            _ = profile.followers  # força a leitura dos metadados
            return profile
        except ConnectionException as e:
            print(f"  consulta GraphQL do perfil recusada ({e.__class__.__name__}); "
                  "tentando o endpoint web_profile_info...")
        time.sleep(random.uniform(3, 6))

    data = L.context.get_json("api/v1/users/web_profile_info/",
                              params={"username": PERFIL_ALVO}).get("data") or {}
    user = data.get("user")
    if not user:
        raise ConnectionException("web_profile_info não retornou o perfil")
    return instaloader.Profile(L.context, user)


def posts_embutidos(L: instaloader.Instaloader, profile: "instaloader.Profile"):
    """Posts que vêm dentro do nó do perfil (acesso anônimo, até 12)."""
    edges = profile._node.get("edge_owner_to_timeline_media", {}).get("edges", [])
    for edge in edges:
        yield instaloader.Post(L.context, edge["node"], profile)


# ==============================================================================
# PIPELINE DE COLETA PÚBLICA
# ==============================================================================
def coletar_instagram_publico(max_posts: int, max_comentarios: int, forcar_login: bool,
                              anonimo: bool = False, cookies_path: str | None = None) -> None:
    L = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        quiet=True,
        max_connection_attempts=2,
        user_agent=USER_AGENT,  # reduz fingerprint de bot
    )

    if anonimo:
        # Modo anônimo: NÃO usa INSTAGRAM_USER, NÃO carrega sessão, NÃO usa cookies.
        # Apenas o endpoint público web_profile_info, que traz os ~12 posts recentes.
        print("Modo anônimo: só os 12 posts mais recentes, sem comentários.")
        max_comentarios = 0
    else:
        # Só entra aqui se o usuário pediu login/cookies explicitamente.
        if not (forcar_login or cookies_path):
            sys.exit("Para coletar com login, use --login ou --cookies <arquivo>. "
                     "Para coleta sem login, use --anonimo.")
        usuario = os.getenv("INSTAGRAM_USER")
        if not usuario:
            sys.exit("Defina a variável de ambiente INSTAGRAM_USER (conta usada para o login).")
        autenticar(L, usuario, forcar_login, cookies_path)

    print(f"Conectando a @{PERFIL_ALVO}...")
    try:
        profile = carregar_perfil(L, anonimo=anonimo)
        seguidores = profile.followers
    except (ConnectionException, LoginRequiredException) as e:
        sys.exit(f"Erro ao acessar @{PERFIL_ALVO}: {e}\n"
                 "Se for 401/429 ('Please wait a few minutes'), o Instagram limitou o acesso: "
                 "aguarde ~30 min e rode de novo. No modo anônimo, se persistir, "
                 "use --cookies ou uma API de scraping gerenciada.")
    data_coleta = datetime.now().strftime("%Y-%m-%d")
    print(f"Perfil encontrado: {seguidores} seguidores. Coletando até {max_posts} posts...")

    registros_posts, registros_comentarios = [], []
    interrompido = None

    try:
        iterador = posts_embutidos(L, profile) if anonimo else profile.get_posts()
        for i, post in enumerate(iterador):
            if i >= max_posts:
                break

            legenda_limpa = limpar_texto_para_hive(post.caption or "")
            pilar = classificar_pilar_conteudo(legenda_limpa)
            data_local = post.date_utc.replace(tzinfo=timezone.utc).astimezone(FUSO_GOIANIA)
            curtidas = max(post.likes or 0, 0)  # -1 quando o perfil oculta curtidas
            qtd_comentarios = post.comments or 0
            taxa = round((curtidas + qtd_comentarios) / seguidores * 100, 2) if seguidores else 0.0

            registros_posts.append({
                "post_shortcode": post.shortcode,
                "data_publicacao": data_local.strftime("%Y-%m-%d"),
                "dia_semana": DIAS_SEMANA[data_local.weekday()],
                "tipo_midia": tipo_da_midia(post),
                "pilar_conteudo": pilar,
                "legenda_limpa": legenda_limpa,
                "curtidas": curtidas,
                "qtd_comentarios": qtd_comentarios,
                "visualizacoes_video": (post.video_view_count or 0) if post.is_video else 0,
                "taxa_engajamento_seguidores_pct": taxa,
                "data_coleta": data_coleta,
            })

            if max_comentarios > 0 and qtd_comentarios > 0:
                try:
                    for j, comment in enumerate(post.get_comments()):
                        if j >= max_comentarios:
                            break
                        texto = limpar_texto_para_hive(comment.text)
                        if len(texto) < 3:
                            continue
                        registros_comentarios.append({
                            "post_shortcode": post.shortcode,
                            "pilar_conteudo": pilar,
                            "autor_hash_lgpd": anonimizar_usuario(comment.owner.username),
                            "texto_comentario": texto,
                            "curtidas_comentario": comment.likes_count or 0,
                            "data_comentario": comment.created_at_utc.strftime("%Y-%m-%d"),
                        })
                        time.sleep(random.uniform(DELAY_COMENTARIO_MIN, DELAY_COMENTARIO_MAX))
                except (ConnectionException, BadResponseException) as e:
                    print(f"    comentários de {post.shortcode} indisponíveis: {e}")

            salvar_csvs(registros_posts, registros_comentarios)
            print(f"  [{i + 1}/{max_posts}] {post.shortcode} ({registros_posts[-1]['tipo_midia']}, "
                  f"{pilar}) ok")
            time.sleep(random.uniform(DELAY_POST_MIN, DELAY_POST_MAX))

    except TooManyRequestsException as e:
        interrompido = f"limite de requisições (429): {e}"
    except (ConnectionException, BadResponseException, LoginRequiredException) as e:
        interrompido = str(e)
    except KeyboardInterrupt:
        interrompido = "interrompido pelo usuário"

    salvar_csvs(registros_posts, registros_comentarios)
    if interrompido:
        print(f"\nColeta interrompida ({interrompido}). Dados parciais foram mantidos.")
        print("Aguarde algumas horas antes de tentar de novo.")
    else:
        print("\nColeta do Instagram concluída!")
    print(f"-> {len(registros_posts)} posts em: {PATH_POSTS}")
    print(f"-> {len(registros_comentarios)} comentários em: {PATH_COMENTARIOS}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Coleta pública do @ninaintercambio")
    parser.add_argument("--login", action="store_true",
                        help="faz login interativo e salva a sessão (requer INSTAGRAM_USER)")
    parser.add_argument("--cookies", type=str, default=None,
                        help="caminho para JSON de cookies exportados do navegador (requer INSTAGRAM_USER)")
    parser.add_argument("--max-posts", type=int, default=30)
    parser.add_argument("--max-comentarios", type=int, default=50,
                        help="comentários por post (0 desativa; ignorado no modo anônimo)")
    parser.add_argument("--anonimo", action="store_true",
                        help="sem login/sessão/cookies: só os 12 posts mais recentes, sem comentários")
    args = parser.parse_args()

    if args.anonimo and (args.login or args.cookies):
        sys.exit("Use --anonimo sozinho, ou escolha --login / --cookies. "
                 "Os modos são mutuamente exclusivos.")

    coletar_instagram_publico(args.max_posts, args.max_comentarios, args.login,
                              args.anonimo, args.cookies)