USE travelmate_analytics;

-- ============================================================================
-- CONSULTA 1: Volume de comentários e engajamento por Tema/Modalidade (YouTube)
-- Objetivo: Identificar quais destinos e programas geram mais debate no mercado.
-- ============================================================================
SELECT 
    tema_pesquisa,
    COUNT(*) AS total_comentarios,
    ROUND((COUNT(*) * 100.0) / SUM(COUNT(*)) OVER(), 2) AS percentual_volume,
    SUM(curtidas_comentario) AS total_curtidas_comentarios,
    ROUND(AVG(curtidas_comentario), 2) AS media_curtidas_por_comentario
FROM youtube_comentarios
GROUP BY tema_pesquisa
ORDER BY total_comentarios DESC;

-- ============================================================================
-- CONSULTA 2: Mapeamento de Medos, Dúvidas e Objeções do Público
-- Objetivo: Quantificar as principais barreiras antes de fechar intercâmbio.
-- ============================================================================
SELECT 
    CASE 
        WHEN LOWER(texto_comentario) RLIKE 'caro|dinheiro|valor|custo|preco|preço|investimento|grana|euro|dolar|dólar' THEN '1. Custo e Planejamento Financeiro'
        WHEN LOWER(texto_comentario) RLIKE 'ingles|inglês|idioma|fluente|basico|básico|falar' THEN '2. Barreira do Idioma (Ingles)'
        WHEN LOWER(texto_comentario) RLIKE 'medo|sozinho|sozinha|inseguranca|insegurança|saudade|ansiedade' THEN '3. Medo e Inseguranca Emocional'
        WHEN LOWER(texto_comentario) RLIKE 'visto|negado|imigracao|imigração|comprovacao|comprovação|passaporte' THEN '4. Burocracia e Visto'
        WHEN LOWER(texto_comentario) RLIKE 'idade|velho|velha|anos|limite' THEN '5. Limite de Idade'
        WHEN LOWER(texto_comentario) RLIKE 'trabalho|emprego|subemprego|salario|salário|pagar' THEN '6. Empregabilidade e Retorno'
        ELSE '7. Outros Assuntos / Relatos Gerais'
    END AS categoria_objecao,
    COUNT(*) AS qtd_mencoes,
    SUM(curtidas_comentario) AS relevancia_likes
FROM youtube_comentarios
GROUP BY 
    CASE 
        WHEN LOWER(texto_comentario) RLIKE 'caro|dinheiro|valor|custo|preco|preço|investimento|grana|euro|dolar|dólar' THEN '1. Custo e Planejamento Financeiro'
        WHEN LOWER(texto_comentario) RLIKE 'ingles|inglês|idioma|fluente|basico|básico|falar' THEN '2. Barreira do Idioma (Ingles)'
        WHEN LOWER(texto_comentario) RLIKE 'medo|sozinho|sozinha|inseguranca|insegurança|saudade|ansiedade' THEN '3. Medo e Inseguranca Emocional'
        WHEN LOWER(texto_comentario) RLIKE 'visto|negado|imigracao|imigração|comprovacao|comprovação|passaporte' THEN '4. Burocracia e Visto'
        WHEN LOWER(texto_comentario) RLIKE 'idade|velho|velha|anos|limite' THEN '5. Limite de Idade'
        WHEN LOWER(texto_comentario) RLIKE 'trabalho|emprego|subemprego|salario|salário|pagar' THEN '6. Empregabilidade e Retorno'
        ELSE '7. Outros Assuntos / Relatos Gerais'
    END
ORDER BY qtd_mencoes DESC;

-- ============================================================================
-- CONSULTA 3: Radar de Desinformação e Leads Desqualificados ("Almoço Grátis")
-- Objetivo: Medir o volume de comentários sobre mitos que geram leads fora do perfil.
-- ============================================================================
SELECT 
    tema_pesquisa,
    COUNT(*) AS total_geral,
    SUM(CASE WHEN LOWER(texto_comentario) RLIKE 'de graca|de graça|gratuito|sem dinheiro|bolsa 100' THEN 1 ELSE 0 END) AS mito_intercambio_gratis,
    SUM(CASE WHEN LOWER(texto_comentario) RLIKE 'sem ingles|sem inglês|nao precisa falar|não precisa falar' THEN 1 ELSE 0 END) AS mito_sem_ingles,
    SUM(CASE WHEN LOWER(texto_comentario) RLIKE 'caminhoneiro|imigrar direto|morar ilegal|so trabalhar|só trabalhar' THEN 1 ELSE 0 END) AS busca_apenas_trabalho_imigracao
FROM youtube_comentarios
GROUP BY tema_pesquisa
ORDER BY total_geral DESC;

-- ============================================================================
-- CONSULTA 4: Ranking de Destinos Mais Citados nos Comentários (Demanda Orgânica)
-- Objetivo: Comparar o interesse espontâneo dos usuários por país.
-- ============================================================================
SELECT 
    pais_citado,
    COUNT(*) AS mencoes,
    SUM(curtidas_comentario) AS total_likes
FROM (
    SELECT 
        curtidas_comentario,
        CASE 
            WHEN LOWER(texto_comentario) LIKE '%irlanda%' OR LOWER(texto_comentario) LIKE '%dublin%' THEN 'Irlanda'
            WHEN LOWER(texto_comentario) LIKE '%canada%' OR LOWER(texto_comentario) LIKE '%canadá%' THEN 'Canada'
            WHEN LOWER(texto_comentario) LIKE '%australia%' OR LOWER(texto_comentario) LIKE '%austrália%' THEN 'Australia'
            WHEN LOWER(texto_comentario) LIKE '%estados unidos%' OR LOWER(texto_comentario) LIKE '%eua%' THEN 'Estados Unidos'
            WHEN LOWER(texto_comentario) LIKE '%malta%' THEN 'Malta'
            WHEN LOWER(texto_comentario) LIKE '%inglaterra%' OR LOWER(texto_comentario) LIKE '%londres%' THEN 'Reino Unido'
            ELSE NULL
        END AS pais_citado
    FROM youtube_comentarios
) sub
WHERE pais_citado IS NOT NULL
GROUP BY pais_citado
ORDER BY mencoes DESC;

-- ============================================================================
-- CONSULTA 5: Evolução Mensal do @ninaintercambio e Posição na Rede TravelMate
-- Fonte: planilha interna de métricas (jul/25 a out/26).
-- Objetivo: Mostrar meses de Top 3 x queda de desempenho e a eficiência por post.
-- ============================================================================
SELECT
    mes_ref,
    posts,
    total_interacoes,
    interacoes_por_post,
    visualizacoes_por_post,
    CONCAT(CAST(posicao_ranking_rede AS STRING), 'º de ', CAST(unidades_na_rede AS STRING)) AS ranking_rede,
    CASE WHEN top3_rede = 1 THEN 'SIM' ELSE 'NAO' END AS top3
FROM instagram_metricas_mensais
ORDER BY mes_ref;

-- ============================================================================
-- CONSULTA 6: Frequência de Postagem x Desempenho, Cruzada com a Demanda (Trends)
-- Objetivo: Testar se postar mais rende mais interação por post e melhor ranking,
--           e se o engajamento acompanha o interesse de busca em Goiás no mês.
-- ============================================================================
SELECT
    CASE WHEN i.posts >= 20 THEN '20+ posts/mes' ELSE 'menos de 20 posts/mes' END AS faixa_frequencia,
    COUNT(*) AS meses,
    ROUND(AVG(i.interacoes_por_post), 1) AS media_interacoes_por_post,
    ROUND(AVG(i.posicao_ranking_rede), 1) AS media_posicao_ranking,
    SUM(i.top3_rede) AS meses_no_top3,
    ROUND(AVG(t.interesse_goias), 1) AS media_interesse_busca_goias
FROM instagram_metricas_mensais i
LEFT JOIN (
    SELECT ano, mes, AVG(interesse) AS interesse_goias
    FROM trends_interesse_tempo
    WHERE regiao = 'Goias' AND termo = 'intercâmbio'
    GROUP BY ano, mes
) t ON t.ano = i.ano AND t.mes = i.mes
GROUP BY CASE WHEN i.posts >= 20 THEN '20+ posts/mes' ELSE 'menos de 20 posts/mes' END;

-- ============================================================================
-- CONSULTA 7: Sazonalidade da Busca por "intercâmbio" — Goiás x Brasil (Google Trends)
-- Objetivo: Indicar os meses de pico para concentrar campanhas e feiras.
-- Obs.: em Goiás só o termo amplo tem volume semanal suficiente no Trends.
-- ============================================================================
SELECT
    mes,
    ROUND(AVG(CASE WHEN regiao = 'Goias'  THEN interesse END), 1) AS interesse_goias,
    ROUND(AVG(CASE WHEN regiao = 'Brasil' THEN interesse END), 1) AS interesse_brasil
FROM trends_interesse_tempo
WHERE termo = 'intercâmbio'
GROUP BY mes
ORDER BY mes;

-- ============================================================================
-- CONSULTA 8: Tendência Anual por Destino e Modalidade no Brasil + Posição de Goiás
-- Objetivo: Ver quais destinos/programas crescem e onde Goiás está acima da média.
-- ============================================================================
SELECT
    t.grupo,
    t.termo,
    t.ano,
    ROUND(AVG(t.interesse), 1) AS interesse_brasil,
    MAX(u.interesse) AS interesse_goias_5anos
FROM trends_interesse_tempo t
LEFT JOIN trends_interesse_uf u
       ON u.termo = t.termo AND u.codigo_uf = 'GO'
WHERE t.regiao = 'Brasil' AND t.grupo IN ('Destinos', 'Modalidades')
GROUP BY t.grupo, t.termo, t.ano
ORDER BY t.grupo, t.termo, t.ano;

-- ============================================================================
-- CONSULTA 9: Posição de Goiás no Interesse Nacional por Termo (Google Trends)
-- Objetivo: Ver em quais destinos/modalidades Goiás busca mais que a média do país
--           (onde vale concentrar tráfego pago — dor do lead desqualificado).
-- ============================================================================
SELECT
    t.grupo,
    t.termo,
    MAX(CASE WHEN t.codigo_uf = 'GO' THEN t.interesse END) AS interesse_goias,
    ROUND(AVG(t.interesse), 1) AS media_ufs,
    MAX(CASE WHEN t.codigo_uf = 'GO' THEN r.ranking END) AS ranking_goias_entre_ufs
FROM trends_interesse_uf t
JOIN (
    SELECT termo, codigo_uf,
           RANK() OVER (PARTITION BY termo ORDER BY interesse DESC) AS ranking
    FROM trends_interesse_uf
) r ON r.termo = t.termo AND r.codigo_uf = t.codigo_uf
WHERE t.grupo IN ('Interesse Geral', 'Destinos', 'Modalidades')
GROUP BY t.grupo, t.termo
ORDER BY ranking_goias_entre_ufs;

-- ============================================================================
-- CONSULTA 10: Que Conteúdo de Intercâmbio Atrai Audiência (YouTube — vídeos)
-- Objetivo: Benchmark de temas e formatos para a pauta do @ninaintercambio.
-- ============================================================================
SELECT
    tema_pesquisa,
    formato,
    COUNT(*) AS qtd_videos,
    ROUND(AVG(visualizacoes / dias_no_ar), 1) AS media_views_por_dia,
    ROUND(AVG(taxa_engajamento_pct), 3) AS media_engajamento_pct
FROM youtube_videos
GROUP BY tema_pesquisa, formato
ORDER BY media_views_por_dia DESC;
