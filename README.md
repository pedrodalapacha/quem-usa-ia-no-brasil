# Quem usa IA no Brasil, e o que falta para o resto usar

> 🚧 **Em construção.** Fase 1 (checagem dos dados) concluída em dezembro de 2026.

**Pergunta central:** quem usa ferramentas de IA generativa no Brasil, o que explica as diferenças entre os grupos e quais barreiras um programa de capacitação poderia resolver?

## O que já foi feito
- **Reprodução das tabelas oficiais.** As tabelas M1 (uso de IA), M2 (finalidade) e M3 (motivos de não uso) do Cetic.br foram recalculadas a partir dos microdados: as proporções batem até a 4ª casa decimal; as margens de erro também, com um fator de escala na variância (1,3009) ainda em confirmação com o Cetic.br.
- **Universo único.** Todas as perguntas usam o mesmo grupo: usuários de internet de 10 anos ou mais (`C3 = 1`). As tabelas publicadas M2 e M3 usam outro universo; a diferença está documentada em [docs/medidas.md](docs/medidas.md).
- **Regra para grupos pequenos**, decidida antes da análise: um grupo só aparece sozinho com pelo menos 300 entrevistados e margem de erro de até ±7,5 pontos ([docs/go_no_go.md](docs/go_no_go.md)).
- **Pesos replicados.** Todas as margens de erro usam os 200 pesos de réplica bootstrap da pesquisa, e não a contagem de linhas ([docs/dicionario_de_dados.md](docs/dicionario_de_dados.md)).

## Como reproduzir
Requer Python 3.14 (Windows, PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\coleta_tic.py
.\.venv\Scripts\python.exe src\tratamento_tic.py
.\.venv\Scripts\python.exe src\rodar_sql.py
.\.venv\Scripts\python.exe src\emp_gonogo.py
```
- `coleta_tic.py` baixa os microdados, o dicionário, as tabelas publicadas e o relatório metodológico da TIC Domicílios 2025 para `data/raw/tic_domicilios_2025/`, e as tabelas, a base por empresa (arquivo `tic_empresas_{2024,2025}_pós_cec_base_de_microdados.zip`), o questionário e o relatório da TIC Empresas 2024 e 2025 para `data/raw/tic_empresas_{ano}/`. Confere o hash SHA-256 de cada base contra a versão usada no projeto; se algo tiver mudado no site do Cetic, ele para com erro (`--base domicilios` ou `--base empresas` baixa só uma pesquisa).
- `emp_gonogo.py` refaz o go/no-go da TIC Empresas (indicador H9, uso de IA): regra de grupos pequenos, variação 2024–2025 e reprodução da base por empresa. Grava `data/processed/tic_empresas_h9.csv`.
- `tratamento_tic.py` rotula as variáveis pelo dicionário oficial, cria as variáveis do projeto, grava `data/processed/tic_individuos.parquet` e gera [docs/perfil_dos_dados.md](docs/perfil_dos_dados.md). Ele para com erro se não reproduzir a proporção e a margem publicadas na tabela M1.
- `rodar_sql.py` executa as consultas de [sql/](sql/) no DuckDB, grava as tabelas analíticas em `data/marts/` e gera [excel/conferencia.xlsx](excel/conferencia.xlsx), que compara 340 células das tabelas M1, M2 e M3 publicadas com os números recalculados (nenhuma divergente; diferenças só de arredondamento).
- [notebooks/03_quem_usa_no_brasil.ipynb](notebooks/03_quem_usa_no_brasil.ipynb) responde às 5 perguntas a partir dos marts e da regressão logística (`src/modelo_logit.py`). Rodar todas as células leva cerca de 2 minutos (3 modelos × 201 ajustes) e grava `data/marts/efeitos_marginais.parquet` e o gráfico em `docs/img/`.
- [notebooks/04_ia_nas_empresas.ipynb](notebooks/04_ia_nas_empresas.ipynb) responde ao capítulo 3 (IA nas empresas, 2024 e 2025) a partir da base por empresa da TIC Empresas: uso por porte, região e 6 mercados, crescimento além da margem e sensibilidade aos fatores de variância provisórios. Usa as funções de `src/emp_gonogo.py`.
- **Painel (Power BI):** abra `powerbi/power-bi-quem-usa-ia-no-brasil.pbip` no Power BI Desktop. Em Transformar dados → Parâmetros, aponte `PastaDados` para a sua pasta `data\marts\`, com a barra no final, e atualize. O projeto é gerado por `src/gerar_pbip.py`.
- **Antes de editar o parâmetro**, rode o comando abaixo uma vez. Ele faz o Git ignorar as mudanças locais no arquivo que guarda o caminho, para que o seu caminho nunca entre num commit:
  ```powershell
  git update-index --skip-worktree powerbi/power-bi-quem-usa-ia-no-brasil.SemanticModel/definition/expressions.tmdl
  ```
  Para desfazer (por exemplo, se o parâmetro precisar mudar no repositório), use `--no-skip-worktree`.

## Fonte e licença
- **Dados:** Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, microdados de indivíduos v1.1 — licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Os dados não estão neste repositório; download em [cetic.br/pt/microdados](https://cetic.br/pt/microdados/).
- **Código:** licença [MIT](LICENSE).
