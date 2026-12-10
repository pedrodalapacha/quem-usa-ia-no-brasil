-- =====================================================================
-- 03_motivos.sql — Pergunta 4
-- Pergunta: por que os usuários de internet que não usaram IA não a usaram, em cada grupo?
-- Universo: usuários de internet que responderam "não" à C13A (C3 = 1 e C13A = 0).
--   Quem respondeu "não sabe" ou "não respondeu" à C13A não foi perguntado sobre motivos.
-- Indicadores: C13C_A_sim (falta de interesse ou necessidade), C13C_B_sim (não conhece),
--   C13C_C_sim (falta de habilidade), C13C_D_sim (segurança ou privacidade), C13C_OUTRO_sim.
--   Múltipla escolha: as proporções não somam 100%.
-- A classificação em barreiras "que um treinamento resolve" ou não fica para a análise
-- (Fase 6), depois de decidida por Pedro.
-- Saída: data/marts/motivos_por_grupo.parquet
-- =====================================================================

CREATE OR REPLACE VIEW motivos_longo AS
UNPIVOT (SELECT QUEST, COLUMNS('^C13C_.*_sim$') FROM pessoas WHERE usuario_internet)
ON COLUMNS('^C13C_.*_sim$')
INTO NAME indicador VALUE valor;

CREATE OR REPLACE VIEW base_motivos AS
SELECT m.indicador, d.dimensao, d.grupo, m.valor, p.PESO, COLUMNS('^rep\d+$')
FROM motivos_longo AS m
JOIN pessoas AS p USING (QUEST)
JOIN dimensoes AS d USING (QUEST);

CREATE OR REPLACE TABLE motivos_por_grupo AS
SELECT * FROM estimar('base_motivos');

COPY (SELECT * FROM motivos_por_grupo ORDER BY indicador, dimensao, grupo)
TO 'data/marts/motivos_por_grupo.parquet' (FORMAT parquet);
