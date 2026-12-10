-- =====================================================================
-- 04_ocupados.sql — Pergunta 5
-- Pergunta: entre os ocupados que usam internet, que parcela usou IA, em cada grupo?
-- Universo: usuários de internet ocupados (C3 = 1 e PEA 1–3).
-- Indicador: usa_ia. Os recortes de atividade (OCUPAÇÃO, CONDIÇÃO DE ATIVIDADE) ficam de fora:
--   dentro dos ocupados eles têm um grupo só.
-- Saída: data/marts/ocupados_uso_ia_por_grupo.parquet
-- =====================================================================

CREATE OR REPLACE VIEW base_ocupados AS
SELECT 'usa_ia' AS indicador, d.dimensao, d.grupo, p.usa_ia AS valor, p.PESO, COLUMNS('^rep\d+$')
FROM pessoas AS p
JOIN dimensoes AS d USING (QUEST)
WHERE p.usuario_internet
  AND p.ocupado
  AND d.dimensao NOT IN ('OCUPAÇÃO', 'CONDIÇÃO DE ATIVIDADE');

CREATE OR REPLACE TABLE ocupados_uso_ia_por_grupo AS
SELECT * FROM estimar('base_ocupados');

COPY (SELECT * FROM ocupados_uso_ia_por_grupo ORDER BY dimensao, grupo)
TO 'data/marts/ocupados_uso_ia_por_grupo.parquet' (FORMAT parquet);
