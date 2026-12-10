-- =====================================================================
-- 06_barreiras.sql — Pergunta 4 (classificação das barreiras)
-- Pergunta: entre os usuários de internet que não usaram IA, quantos têm barreiras que um
--   treinamento resolve, quantos só não veem interesse e quantos têm as duas coisas?
-- Classificação decidida por Pedro em 10/12/2026, ANTES deste cálculo (docs/go_no_go.md):
--   treinável = B (não conhece) ou C (falta de habilidade); A = falta de interesse (não treinável);
--   D = privacidade, reportada à parte (não entra em "treinável"); "outro" fora da classificação.
-- Universo: usuários de internet que responderam "não" à C13A (C3 = 1 e C13A = 0).
-- Saída: data/marts/barreiras_por_grupo.parquet
-- =====================================================================

-- Pergunta: em que situação está cada pessoa que não usa IA? (uma linha por pessoa)
CREATE OR REPLACE VIEW barreiras_pessoa AS
WITH flags AS (
    SELECT QUEST,
           (C13C_B_sim = 1 OR C13C_C_sim = 1) AS treinavel,
           (C13C_A_sim = 1)                   AS interesse,
           (C13C_D_sim = 1)                   AS privacidade
    FROM pessoas
    WHERE usuario_internet
      AND C13C_A_sim IS NOT NULL   -- só quem foi perguntado sobre motivos (C13A = 0)
)
SELECT QUEST,
       -- Indicadores independentes
       treinavel::DOUBLE                         AS tem_barreira_treinavel,
       privacidade::DOUBLE                       AS privacidade,
       -- Divisão sem sobreposição: cada pessoa cai em exatamente uma destas quatro
       (treinavel AND NOT interesse)::DOUBLE     AS div_so_treinaveis,
       (treinavel AND interesse)::DOUBLE         AS div_mistas,
       (interesse AND NOT treinavel)::DOUBLE     AS div_so_falta_interesse,
       (NOT treinavel AND NOT interesse)::DOUBLE AS div_nenhuma_de_a_b_c
FROM flags;

CREATE OR REPLACE VIEW barreiras_longo AS
UNPIVOT barreiras_pessoa
ON COLUMNS(* EXCLUDE (QUEST))
INTO NAME indicador VALUE valor;

CREATE OR REPLACE VIEW base_barreiras AS
SELECT b.indicador, d.dimensao, d.grupo, b.valor, p.PESO, COLUMNS('^rep\d+$')
FROM barreiras_longo AS b
JOIN pessoas AS p USING (QUEST)
JOIN dimensoes AS d USING (QUEST);

CREATE OR REPLACE TABLE barreiras_por_grupo AS
SELECT * FROM estimar('base_barreiras');

COPY (SELECT * FROM barreiras_por_grupo ORDER BY indicador, dimensao, grupo)
TO 'data/marts/barreiras_por_grupo.parquet' (FORMAT parquet);
