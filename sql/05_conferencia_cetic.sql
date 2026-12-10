-- =====================================================================
-- 05_conferencia_cetic.sql — Conferência
-- Pergunta: com o universo que o próprio Cetic usou, reproduzimos as tabelas M1, M2 e M3?
-- Universos do Cetic (ver docs/medidas.md):
--   M1: usuários de internet (C3 = 1)            → igual ao do projeto (01_uso_ia.sql)
--   M2: quem respondeu "sim" à C13A, sem filtrar C3
--   M3: quem respondeu "não" à C13A, sem filtrar C3
-- Saída: data/marts/conferencia_cetic.parquet (comparada às tabelas publicadas em src/rodar_sql.py)
-- =====================================================================

CREATE OR REPLACE VIEW base_m2_cetic AS
SELECT f.indicador, d.dimensao, d.grupo, f.valor, p.PESO, COLUMNS('^rep\d+$')
FROM (UNPIVOT (SELECT QUEST, COLUMNS('^C13B_.*_sim$') FROM pessoas)
      ON COLUMNS('^C13B_.*_sim$') INTO NAME indicador VALUE valor) AS f
JOIN pessoas AS p USING (QUEST)
JOIN dimensoes AS d USING (QUEST);

CREATE OR REPLACE VIEW base_m3_cetic AS
SELECT m.indicador, d.dimensao, d.grupo, m.valor, p.PESO, COLUMNS('^rep\d+$')
FROM (UNPIVOT (SELECT QUEST, COLUMNS('^C13C_.*_sim$') FROM pessoas)
      ON COLUMNS('^C13C_.*_sim$') INTO NAME indicador VALUE valor) AS m
JOIN pessoas AS p USING (QUEST)
JOIN dimensoes AS d USING (QUEST);

CREATE OR REPLACE TABLE conferencia_cetic AS
SELECT 'M1' AS tabela, * FROM uso_ia_por_grupo
UNION ALL SELECT 'M2', * FROM estimar('base_m2_cetic')
UNION ALL SELECT 'M3', * FROM estimar('base_m3_cetic');

COPY (SELECT * FROM conferencia_cetic ORDER BY tabela, indicador, dimensao, grupo)
TO 'data/marts/conferencia_cetic.parquet' (FORMAT parquet);
