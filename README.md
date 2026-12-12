# A IA se espalha rápido, mas de forma desigual: onde o Brasil está?

> 🚧 **Em construção.** Fase 1 (checagem dos dados) concluída em dezembro de 2026.

**Pergunta central:** quanto cresce o uso de IA no Brasil e para quem, em três lentes: o Brasil no mundo (Microsoft AI Diffusion), as pessoas (TIC Domicílios 2025) e as empresas (TIC Empresas 2024 e 2025)?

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
.\.venv\Scripts\python.exe src\marts_panorama.py
.\.venv\Scripts\python.exe src\gerar_pbip.py
```
- `coleta_tic.py` baixa os microdados, o dicionário, as tabelas publicadas e o relatório metodológico da TIC Domicílios 2025 para `data/raw/tic_domicilios_2025/`, e as tabelas, a base por empresa (arquivo `tic_empresas_{2024,2025}_pós_cec_base_de_microdados.zip`), o questionário e o relatório da TIC Empresas 2024 e 2025 para `data/raw/tic_empresas_{ano}/`. Baixa também o CSV por país e o relatório do 2º trimestre de 2026 do Microsoft AI Diffusion para `data/raw/microsoft_ai_diffusion/`, com endereços presos a um commit do repositório da Microsoft. Confere o hash SHA-256 de cada arquivo contra a versão usada no projeto; se algo tiver mudado na origem, ele para com erro (`--base domicilios`, `--base empresas` ou `--base microsoft` baixa só uma fonte).
- `emp_gonogo.py` refaz o go/no-go da TIC Empresas (indicador H9, uso de IA): regra de grupos pequenos, variação 2024–2025 e reprodução da base por empresa. Grava `data/processed/tic_empresas_h9.csv`.
- `marts_panorama.py` grava os marts das telas Mundo e Empresas: `data/marts/microsoft_ai_diffusion.parquet` (147 economias e o valor do mundo, que vem do relatório) e `data/marts/empresas_uso_ia.parquet` (uso de IA por setor, porte e região, 2024 e 2025, com a variação e a sua margem).
- `tratamento_tic.py` rotula as variáveis pelo dicionário oficial, cria as variáveis do projeto, grava `data/processed/tic_individuos.parquet` e gera [docs/perfil_dos_dados.md](docs/perfil_dos_dados.md). Ele para com erro se não reproduzir a proporção e a margem publicadas na tabela M1.
- `rodar_sql.py` executa as consultas de [sql/](sql/) no DuckDB, grava as tabelas analíticas em `data/marts/` e gera [excel/conferencia.xlsx](excel/conferencia.xlsx), que compara 340 células das tabelas M1, M2 e M3 publicadas com os números recalculados (nenhuma divergente; diferenças só de arredondamento).
- [notebooks/03_quem_usa_no_brasil.ipynb](notebooks/03_quem_usa_no_brasil.ipynb) responde às 5 perguntas a partir dos marts e da regressão logística (`src/modelo_logit.py`). Rodar todas as células leva cerca de 2 minutos (3 modelos × 201 ajustes) e grava `data/marts/efeitos_marginais.parquet` e o gráfico em `docs/img/`.
- [notebooks/04_ia_nas_empresas.ipynb](notebooks/04_ia_nas_empresas.ipynb) responde ao capítulo 3 (IA nas empresas, 2024 e 2025) a partir da base por empresa da TIC Empresas: uso por porte, região e 6 mercados, crescimento além da margem e sensibilidade aos fatores de variância provisórios. Usa as funções de `src/emp_gonogo.py`.
- **Painel (Power BI), 6 telas:** Introdução, Mundo, Quem usa, Quem não usa, Empresas e Conclusão. Abra `powerbi/power-bi-quem-usa-ia-no-brasil.pbip` no Power BI Desktop. Em Transformar dados → Parâmetros, aponte `PastaDados` para a sua pasta `data\marts\`, com a barra no final, e atualize. O projeto é gerado por `src/gerar_pbip.py`.
- **Antes de editar o parâmetro**, rode o comando abaixo uma vez. Ele faz o Git ignorar as mudanças locais no arquivo que guarda o caminho, para que o seu caminho nunca entre num commit:
  ```powershell
  git update-index --skip-worktree powerbi/power-bi-quem-usa-ia-no-brasil.SemanticModel/definition/expressions.tmdl
  ```
  Para desfazer (por exemplo, se o parâmetro precisar mudar no repositório), use `--no-skip-worktree`.

## Método
Notas de método que ficavam embaixo dos gráficos do painel e saíram das telas para deixá-las mais enxutas (12/12/2026). O texto é o mesmo das notas.
- **Mundo (tela 2).** O valor "Mundo" (barra coral) é o do relatório, ponderado pela população de 15 a 64 anos; a média simples dos 147 países seria 19,9%. "América Latina" são os 19 países de língua espanhola ou portuguesa do arquivo. A telemetria mede o uso dos produtos da Microsoft e não se compara com pesquisas como a TIC.
- **Quem usa (tela 3).** Com o resto do perfil igual, sem diferença conclusiva: sexo, região e cor ou raça (sem ajuste, pessoas pretas e pardas usam menos; a diferença acompanha classe, escolaridade e área, que também são desigualdades raciais). Só aparecem efeitos significativos após correção de Holm (17 testes); os intervalos de 95% e os percentuais sem ajuste estão na dica de cada barra. Associação, não causa. O modelo usa 16 anos ou mais; o pré-registrado, com 10 a 15 anos, está no [notebook 03](notebooks/03_quem_usa_no_brasil.ipynb).
- **Quem não usa (tela 4).** Todos os valores da tela passam na regra do projeto (n ≥ 300 e margem ≤ ±7,5 pontos). Na dica de cada barra: margem, definição e o valor entre quem trabalha (inclui autônomos e empregadores). A base não identifica o motivo principal, e pode haver tendência a responder "sim" a vários itens.
- **Empresas (tela 5).** Nos rótulos, variação conclusiva em roxo e dentro da margem em malva; a barra roxa é a maior de cada recorte. Variação conclusiva: maior que a margem da diferença, √(m₂₀₂₄² + m₂₀₂₅²). Construção (+5,2 contra ±4,6) é a variação conclusiva mais perto da margem. Serviços (3 setores): sem conclusão sobre eles; dado publicado pelo Cetic, sem reprodução (2025): transporte 16,5%; imobiliárias, profissionais e administrativas 24,3%; artes e outros serviços 18,7%.

## Próximos passos
- **Modelos de IA mais usados:** fica fora deste painel.
- **Avanço entre as pessoas:** a TIC Domicílios tem um só ano com a pergunta de IA; a próxima edição permite medir o crescimento.
- **Fatores de variância** (1,3009 na TIC Domicílios; 1,1534 e 1,1745 na TIC Empresas): provisórios até a resposta do Cetic.

## Fonte e licença
- **Dados:**
  - Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, microdados de indivíduos v1.1, e Pesquisa TIC Empresas 2024 e 2025 (tabelas e arquivo `tic_empresas_{ano}_pós_cec_base_de_microdados.zip`) — licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Download em [cetic.br/pt/microdados](https://cetic.br/pt/microdados/).
  - Microsoft AI Economy Institute, [AI Diffusion Report](https://github.com/microsoft/ai-diffusion-report), atualização do 2º trimestre de 2026 — licença MIT.
  - Os dados brutos não estão neste repositório; só os marts agregados em `data/marts/`.
- **Código:** licença [MIT](LICENSE).
