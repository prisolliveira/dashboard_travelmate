-- Criação do banco de dados do projeto
CREATE DATABASE IF NOT EXISTS travelmate_analytics;
USE travelmate_analytics;

-- Tabela 1: Comentários Públicos do Mercado (YouTube Data API v3)
DROP TABLE IF EXISTS youtube_comentarios;
CREATE EXTERNAL TABLE youtube_comentarios (
    id_comentario STRING,
    tema_pesquisa STRING,
    termo_busca STRING,
    video_id STRING,
    video_titulo STRING,
    autor_hash_lgpd STRING,
    texto_comentario STRING,
    curtidas_comentario INT,
    data_publicacao STRING,
    data_coleta STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/youtube_comentarios/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Tabela 2: Desempenho de Postagens (@ninaintercambio)
DROP TABLE IF EXISTS instagram_posts;
CREATE EXTERNAL TABLE instagram_posts (
    post_shortcode STRING,
    data_publicacao STRING,
    dia_semana STRING,
    tipo_midia STRING,
    pilar_conteudo STRING,
    legenda_limpa STRING,
    curtidas INT,
    qtd_comentarios INT,
    visualizacoes_video INT,
    taxa_engajamento_seguidores_pct DOUBLE,
    data_coleta STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/instagram_posts/'
TBLPROPERTIES ("skip.header.line.count"="1");
-- Tabela 3: Comentários Públicos dos Posts (@ninaintercambio) — autores anonimizados (SHA-256)
DROP TABLE IF EXISTS instagram_comentarios;
CREATE EXTERNAL TABLE instagram_comentarios (
    post_shortcode STRING,
    pilar_conteudo STRING,
    autor_hash_lgpd STRING,
    texto_comentario STRING,
    curtidas_comentario INT,
    data_comentario STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/instagram_comentarios/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Tabela 4: Metadados de Vídeos sobre Intercâmbio (YouTube Data API v3)
DROP TABLE IF EXISTS youtube_videos;
CREATE EXTERNAL TABLE youtube_videos (
    video_id STRING,
    tema_pesquisa STRING,
    termo_busca STRING,
    titulo STRING,
    canal STRING,
    data_publicacao STRING,
    ano_publicacao INT,
    dias_no_ar INT,
    duracao_seg INT,
    formato STRING,
    visualizacoes BIGINT,
    curtidas BIGINT,
    comentarios BIGINT,
    taxa_engajamento_pct DOUBLE,
    data_coleta STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/youtube_videos/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Tabela 5: Interesse de Busca ao Longo do Tempo (Google Trends — Goiás x Brasil)
DROP TABLE IF EXISTS trends_interesse_tempo;
CREATE EXTERNAL TABLE trends_interesse_tempo (
    grupo STRING,
    termo STRING,
    regiao STRING,
    semana STRING,
    ano INT,
    mes INT,
    interesse INT,
    data_coleta STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/trends_tempo/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Tabela 6: Interesse de Busca por Estado (Google Trends — Goiás x demais UFs)
DROP TABLE IF EXISTS trends_interesse_cidades;
DROP TABLE IF EXISTS trends_interesse_uf;
CREATE EXTERNAL TABLE trends_interesse_uf (
    grupo STRING,
    termo STRING,
    uf STRING,
    codigo_uf STRING,
    interesse INT,
    data_coleta STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/trends_uf/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Tabela 7: Métricas Mensais do Instagram @ninaintercambio (planilha interna da TravelMate)
-- Jul/25 a Out/26, com a posição da unidade no ranking de engajamento da rede TravelMate.
DROP TABLE IF EXISTS instagram_metricas_mensais;
CREATE EXTERNAL TABLE instagram_metricas_mensais (
    mes_ref STRING,
    ano INT,
    mes INT,
    posts INT,
    visualizacoes INT,
    curtidas INT,
    comentarios INT,
    compartilhamentos INT,
    reposts INT,
    total_interacoes INT,
    interacoes_por_post DOUBLE,
    visualizacoes_por_post DOUBLE,
    posicao_ranking_rede INT,
    unidades_na_rede INT,
    top3_rede INT,
    observacao STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ';'
STORED AS TEXTFILE
LOCATION '/projeto_travelmate/instagram_metricas/'
TBLPROPERTIES ("skip.header.line.count"="1");
