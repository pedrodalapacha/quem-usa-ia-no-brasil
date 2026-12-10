-- =====================================================================
-- 02_finalidade.sql — Pergunta 3
-- Pergunta: para que os usuários de IA a usaram (trabalho, estudo, uso pessoal, outra), em cada grupo?
-- Universo: usuários de internet que usaram IA (C3 = 1 e C13A = 1).
-- Indicadores: C13B_A_sim (trabalho), C13B_B_sim (estudo), C13B_C_sim (pessoal), C13B_OUTRO_sim.
--   Cada um é uma resposta de múltipla escolha: as proporções não somam 100%.
-- Saída: data/marts/finalidade_por_grupo.parquet
-- =====================================================================

-- As 4 colunas de finalidade viram linhas (indicador, valor).
-- UNPIVOT descarta valores vazios: quem não foi perguntado (C13B = 99) sai sozinho do denominador.
CREATE OR REPLACE VIEW finalidade_longo AS
UNPIVOT (SELECT QUEST, COLUMNS('^C13B_.*_sim$') FROM pessoas WHERE usuario_internet)
ON COLUMNS('^C13B_.*_sim$')
INTO NAME indicador VALUE valor;

CREATE OR REPLACE VIEW base_finalidade AS
SELECT f.indicador, d.dimensao, d.grupo, f.valor, p.PESO, COLUMNS('^rep\d+$')
FROM finalidade_longo AS f
JOIN pessoas AS p USING (QUEST)
JOIN dimensoes AS d USING (QUEST);

CREATE OR REPLACE TABLE finalidade_por_grupo AS
SELECT * FROM estimar('base_finalidade');

COPY (SELECT * FROM finalidade_por_grupo ORDER BY indicador, dimensao, grupo)
TO 'data/marts/finalidade_por_grupo.parquet' (FORMAT parquet);
