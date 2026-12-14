-- =====================================================================
-- Consultas de demonstração dos KPIs no DW (SQLite e MySQL)
-- =====================================================================

-- 1) Painel geral dos KPIs (Entrega 1, item 9)
--    TMA e TMPR na mesma base (encerrados); SLA com tempo e meta em minutos úteis
SELECT COUNT(*)                                                               AS volume,
       ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_atendimento_util_min END) / 60, 1) AS tma_util_h,
       ROUND(AVG(CASE WHEN s.situacao = 'Encerrado' THEN f.tempo_1a_resposta_util_min END) / 60, 1) AS tmpr_util_h,
       ROUND(100.0 * AVG(f.flag_fcr), 1)                                      AS pct_fcr,
       ROUND(100.0 * AVG(f.flag_sla_ok), 1)                                   AS pct_sla_solucao,
       ROUND(100.0 * AVG(f.flag_sla_resposta_ok), 1)                          AS pct_sla_resposta,
       ROUND(100.0 * AVG(f.flag_reaberto), 1)                                 AS pct_reabertura
FROM fato_atendimento f
JOIN dim_status s ON s.sk_status = f.sk_status;

-- 2) Volume e % SLA por ano (tendência / queda na pandemia)
SELECT t.ano, COUNT(*) AS chamados, ROUND(100.0 * AVG(f.flag_sla_ok), 1) AS pct_sla_solucao,
       ROUND(100.0 * AVG(f.flag_sla_resposta_ok), 1) AS pct_sla_resposta
FROM fato_atendimento f
JOIN dim_tempo t ON t.sk_tempo = f.sk_data_abertura
GROUP BY t.ano ORDER BY t.ano;

-- 3) Sazonalidade: média diária de chamados em período letivo x recesso
SELECT t.periodo_academico,
       COUNT(f.id_chamado)                                         AS chamados,
       COUNT(DISTINCT t.sk_tempo)                                  AS dias_uteis,
       ROUND(1.0 * COUNT(f.id_chamado) / COUNT(DISTINCT t.sk_tempo), 2) AS chamados_por_dia_util
FROM dim_tempo t
LEFT JOIN fato_atendimento f ON f.sk_data_abertura = t.sk_tempo
WHERE t.dia_util = 1 AND t.data BETWEEN '2017-03-22' AND '2026-09-18'
GROUP BY t.periodo_academico;

-- 4) % SLA por área e problema (drill-down Área > Problema)
SELECT c.area, c.problema, c.sla_descricao, COUNT(*) AS chamados,
       ROUND(100.0 * AVG(f.flag_sla_ok), 1) AS pct_sla_solucao,
       ROUND(100.0 * AVG(f.flag_sla_resposta_ok), 1) AS pct_sla_resposta
FROM fato_atendimento f
JOIN dim_categoria c ON c.sk_categoria = f.sk_categoria
GROUP BY c.area, c.problema, c.sla_descricao
ORDER BY c.area, chamados DESC;

-- 5) Demanda por centro e setor (Centro > Setor)
SELECT so.centro, so.setor, COUNT(*) AS chamados
FROM fato_atendimento f
JOIN dim_solicitante so ON so.sk_solicitante = f.sk_solicitante
GROUP BY so.centro, so.setor
ORDER BY chamados DESC;

-- 6) Eficiência por nível e técnico (Nível > Técnico)
SELECT a.nivel, a.tecnico, COUNT(*) AS chamados,
       ROUND(AVG(f.tempo_atendimento_util_min) / 60, 1) AS tma_util_h,
       ROUND(100.0 * AVG(f.flag_fcr), 1) AS pct_fcr
FROM fato_atendimento f
JOIN dim_atendente a ON a.sk_atendente = f.sk_atendente
GROUP BY a.nivel, a.tecnico
ORDER BY chamados DESC;

-- 7) Chamados por prédio
SELECT l.predio, COUNT(*) AS chamados
FROM fato_atendimento f JOIN dim_local l ON l.sk_local = f.sk_local
GROUP BY l.predio ORDER BY chamados DESC;
