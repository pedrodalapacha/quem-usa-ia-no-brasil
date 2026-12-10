-- =====================================================================
-- 01_uso_ia.sql — Pergunta 1
-- Pergunta: que parcela dos usuários de internet usou IA generativa, em cada grupo?
-- Universo: usuários de internet (C3 = 1). Indicador: usa_ia (C13A = 1).
-- Saída: data/marts/uso_ia_por_grupo.parquet
-- =====================================================================

CREATE OR REPLACE VIEW base_uso_ia AS
SELECT 'usa_ia' AS indicador, d.dimensao, d.grupo, p.usa_ia AS valor, p.PESO, COLUMNS('^rep\d+$')
FROM pessoas AS p
JOIN dimensoes AS d USING (QUEST)
WHERE p.usuario_internet;

CREATE OR REPLACE TABLE uso_ia_por_grupo AS
SELECT * FROM estimar('base_uso_ia');

COPY (SELECT * FROM uso_ia_por_grupo ORDER BY dimensao, grupo)
TO 'data/marts/uso_ia_por_grupo.parquet' (FORMAT parquet);
