-- =====================================================================
-- 00_base.sql — base, recortes e a macro de estimação
-- Projeto: Quem usa IA no Brasil (TIC Domicílios 2025, Cetic.br, CC BY 4.0)
-- Entrada: data/processed/tic_individuos.parquet (gerado por src/tratamento_tic.py)
-- =====================================================================

-- Pergunta: quem são os entrevistados? Uma linha por pessoa, com pesos e réplicas.
CREATE OR REPLACE VIEW pessoas AS
SELECT * FROM read_parquet('data/processed/tic_individuos.parquet');

-- Pergunta: em que grupo de cada recorte cada pessoa está?
-- Formato longo: uma linha por (pessoa, recorte). Assim, uma única consulta
-- calcula todos os recortes de uma vez (GROUP BY dimensao, grupo).
-- Os nomes dos recortes seguem os das tabelas do Cetic, para facilitar a conferência.
CREATE OR REPLACE TABLE dimensoes AS
SELECT QUEST, 'TOTAL'                 AS dimensao, 'Total'          AS grupo FROM pessoas
UNION ALL SELECT QUEST, 'ÁREA',                  AREA_rot          FROM pessoas
UNION ALL SELECT QUEST, 'REGIÃO',                COD_REGIAO_2_rot  FROM pessoas
UNION ALL SELECT QUEST, 'SEXO',                  SEXO_rot          FROM pessoas
UNION ALL SELECT QUEST, 'COR OU RAÇA',           RACA_rot          FROM pessoas
UNION ALL SELECT QUEST, 'GRAU DE INSTRUÇÃO',     GRAU_INST_1_rot   FROM pessoas
UNION ALL SELECT QUEST, 'FAIXA ETÁRIA',          FAIXA_ETARIA_rot  FROM pessoas
UNION ALL SELECT QUEST, 'CLASSE SOCIAL',         CLASSE_2015_rot   FROM pessoas
UNION ALL SELECT QUEST, 'CLASSE (A+B, C, DE)',   classe_3          FROM pessoas
UNION ALL SELECT QUEST, 'CONDIÇÃO DE ATIVIDADE', PEA_2_rot         FROM pessoas
UNION ALL SELECT QUEST, 'OCUPAÇÃO',              ocupado_rot       FROM pessoas
UNION ALL SELECT QUEST, 'TIPO DE OCUPAÇÃO',      TIPO_OCUP_rot     FROM pessoas;

-- Macro: proporção ponderada + margem de erro por pesos replicados + regra para grupos pequenos.
-- Entrada: uma tabela/visão com as colunas indicador, dimensao, grupo, valor (0/1), PESO, rep1..rep200.
-- Método (igual a src/estimativas.py):
--   p      = Σ(valor·PESO) / Σ(PESO)
--   p_r    = Σ(valor·rep_r) / Σ(rep_r), para r = 1..200
--   var    = 1,3009 × Σ(p_r − média das p_r)² / 199      (fator confirmado pelo Cetic.br, ver docs/dicionario_de_dados.md)
--   margem = 1,96 × √var
CREATE OR REPLACE MACRO estimar(tabela) AS TABLE
WITH agregado AS (
    -- Uma linha por grupo: n, estimativa pontual e as 200 estimativas de réplica (uma coluna cada).
    -- Os dois COLUMNS(...) iguais na mesma expressão se expandem juntos: rep1 com rep1, rep2 com rep2...
    SELECT indicador, dimensao, grupo,
           count(*)                         AS n,
           sum(valor * PESO) / sum(PESO)    AS p,
           -- NULLIF: numa réplica em que nenhum entrevistado do grupo foi sorteado (soma dos pesos = 0),
           -- a estimativa é indefinida (0/0) e fica vazia, em vez de virar erro.
           sum(valor * COLUMNS('^rep\d+$')) / NULLIF(sum(COLUMNS('^rep\d+$')), 0)
    FROM query_table(tabela)
    GROUP BY indicador, dimensao, grupo
),
longo AS (
    -- As 200 colunas de réplica viram 200 linhas por grupo (INCLUDE NULLS mantém as réplicas vazias,
    -- para que a contagem de réplicas continue sendo 200).
    SELECT * FROM agregado
    UNPIVOT INCLUDE NULLS (p_r FOR replica IN (COLUMNS(* EXCLUDE (indicador, dimensao, grupo, n, p))))
),
desvios AS (
    -- Função de janela: põe ao lado de cada réplica a média das 200 réplicas do mesmo grupo,
    -- sem colapsar as linhas (é isso que PARTITION BY faz, diferente de GROUP BY).
    SELECT *, avg(p_r) OVER (PARTITION BY indicador, dimensao, grupo) AS media_r
    FROM longo
),
variancia AS (
    -- Réplicas vazias ficam fora da soma (sum ignora NULL). Só ocorrem em grupos minúsculos,
    -- que já não passam na regra para grupos pequenos.
    SELECT indicador, dimensao, grupo, n, p,
           count(*)                                      AS n_replicas,
           count(p_r)                                    AS replicas_validas,
           1.3009 * sum(power(p_r - media_r, 2)) / 199   AS var
    FROM desvios
    GROUP BY indicador, dimensao, grupo, n, p
)
SELECT indicador, dimensao, grupo, n, n_replicas, replicas_validas,
       100 * p                                         AS proporcao,
       100 * 1.96 * sqrt(var)                          AS margem,
       n >= 300 AND 100 * 1.96 * sqrt(var) <= 7.5      AS passa_regra
FROM variancia;
