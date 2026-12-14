# A IA se espalha rápido, mas de forma desigual: onde o Brasil está?

Painel em Power BI, em 6 telas, sobre o uso de inteligência artificial no Brasil em três lentes: o Brasil no mundo (Microsoft AI Diffusion), as pessoas (TIC Domicílios 2025) e as empresas (TIC Empresas 2024 e 2025). Dezembro de 2026.

**Pergunta central:** quanto cresce o uso de IA no Brasil, e para quem?

## Ferramentas e o que cada uma fez
- **Python (pandas):**
  - `src/coleta_tic.py` baixa os dados das três fontes e confere o hash SHA-256 de cada arquivo contra a versão usada no projeto.
  - `src/tratamento_tic.py` rotula e trata a base de indivíduos da TIC Domicílios 2025.
  - `src/estimativas.py` calcula proporções e margens de erro com os 200 pesos de réplica da pesquisa.
  - `src/modelo_logit.py` ajusta a regressão logística ponderada, calcula os efeitos marginais médios e aplica a correção de Holm (statsmodels).
  - `src/emp_gonogo.py` faz o go/no-go da TIC Empresas (indicador H9), e `src/marts_panorama.py` grava os marts das telas Mundo e Empresas.
  - Os notebooks [03](notebooks/03_quem_usa_no_brasil.ipynb) e [04](notebooks/04_ia_nas_empresas.ipynb) respondem às perguntas das pessoas e das empresas.
- **SQL (DuckDB):** as consultas de [sql/](sql/) (`00_base.sql` a `06_barreiras.sql`), executadas por `src/rodar_sql.py`, geram os marts agregados de `data/marts/`.
- **Power BI:** `src/gerar_pbip.py` gera o modelo semântico em TMDL, com as medidas em DAX, e o relatório PBIP (formato PBIR), sem cliques. O que é ajustado à mão no Desktop volta para o script.
- **Excel:** [excel/conferencia.xlsx](excel/conferencia.xlsx), gerado por `src/rodar_sql.py`, confere os números recalculados com as tabelas oficiais do Cetic.br.

## O painel
![Tela 1 do painel: Introdução](docs/img/painel_tela1_introducao.png)
*Tela 1 · Introdução: os dois números de crescimento, cada um na sua fonte, e por que não compará-los.*

![Tela 3 do painel: Quem usa](docs/img/painel_tela3_quem_usa.png)
*Tela 3 · Quem usa: entre pessoas de perfil parecido, escolaridade e idade são o que mais separa quem usa de quem não usa.*

![Tela 5 do painel: Empresas](docs/img/painel_tela5_empresas.png)
*Tela 5 · Empresas: uso de IA em 2025 e variação desde 2024, por setor, porte ou região (seletor).*

[Ver as 6 telas em PDF](docs/painel_quem_usa_ia.pdf) (não precisa de Power BI).

Antes: prévias das telas [1](docs/img/previa_tela1.png), [2](docs/img/previa_tela2.png), [3](docs/img/previa_tela3.png), [4](docs/img/previa_tela4.png) (primeira versão: [v1](docs/img/previa_tela4_v1.png)) e [5](docs/img/previa_tela5.png).

As 6 telas:
1. **Introdução:** os dois números de crescimento, cada um na sua fonte, e por que não compará-los.
2. **Mundo:** o Brasil diante do mundo e da América Latina.
3. **Quem usa:** o que mais pesa entre as pessoas, com o resto do perfil igual (regressão logística, efeitos marginais).
4. **Quem não usa:** o que citaram os que não usam.
5. **Empresas:** por setor, porte e região, de 2024 a 2025.
6. **Conclusão:** o que avança e para quem.

## Principais resultados
Cada número vem da sua fonte. As três fontes medem coisas diferentes e não se comparam entre si.
- **Brasil no mundo (estimativa da Microsoft por telemetria, sem margem de erro).** 20,2% das pessoas de 15 a 64 anos usaram IA no 2º trimestre de 2026, contra 18,8% no mundo; eram 15,6% em meados de 2025. O Brasil é o 58º de 147 economias e fica no meio da América Latina, praticamente empatado com Equador (20,3%) e El Salvador (20,1%).
- **Quem usa (TIC Domicílios 2025).** 32,5% dos usuários de internet usaram IA nos últimos 3 meses (±2,1 pontos). Entre pessoas de perfil parecido, escolaridade e idade são o que mais separa quem usa de quem não usa: curso superior tem +28,0 pontos na chance de usar IA em relação ao ensino médio, e 60 anos ou mais tem −30,8 pontos em relação a 25 a 34 anos. Associação, não causa.
- **Quem não usa (TIC Domicílios 2025).** Dois em cada três que não usam (66,3%) citaram não conhecer ou não saber usar, mas só 18,6% citaram apenas isso, sem falta de interesse. 63,3% citaram preocupação com segurança ou privacidade. Os motivos são de múltipla escolha: os números dizem quantos citaram.
- **Empresas (TIC Empresas 2024 e 2025).** O uso de IA nas empresas com 10 pessoas ou mais subiu de 12,9% para 17,5% (+4,5 ±2,3 pontos). É maior nas grandes (49,5% nas de 250 pessoas ou mais; 14,9% nas de 10 a 49) e em Informação e comunicação (48,8%). A pergunta é feita só a empresas com área ou especialista de TI.
- **Síntese (opinião).** A IA se espalha rápido, mas alcança mais quem já tem mais escolaridade e as empresas maiores.

## Como os números foram validados
- **Reprodução das tabelas oficiais.** As tabelas M1 (uso de IA), M2 (finalidade) e M3 (motivos de não uso) do Cetic.br foram recalculadas a partir dos microdados: as proporções batem até a 4ª casa decimal; as margens de erro também, com um fator de escala na variância (1,3009) confirmado pelo Cetic.br.
- **Universo único.** Todas as estimativas usam usuários de internet de 10 anos ou mais (`C3 = 1`); o modelo da tela 3 usa 16 anos ou mais (e a dica por idade da tela 4 também). As tabelas publicadas M2 e M3 usam outro universo; a diferença está documentada em [docs/medidas.md](docs/medidas.md).
- **Regra para grupos pequenos**, decidida antes da análise: um grupo só aparece sozinho com pelo menos 300 entrevistados e margem de erro de até ±7,5 pontos ([docs/go_no_go.md](docs/go_no_go.md)).
- **Pesos replicados.** Todas as margens de erro usam os 200 pesos de réplica bootstrap da pesquisa, e não a contagem de linhas ([docs/dicionario_de_dados.md](docs/dicionario_de_dados.md)).
- **Conferência em Excel.** [excel/conferencia.xlsx](excel/conferencia.xlsx) compara 340 células das tabelas M1, M2 e M3 publicadas com os números recalculados (nenhuma divergente; diferenças só de arredondamento).

## Método
Notas de método de cada tela do painel.
- **Mundo (tela 2).** O valor "Mundo" (barra coral) é o do relatório, ponderado pela população de 15 a 64 anos; a média simples dos 147 países seria 19,9%. "América Latina" são os 19 países de língua espanhola ou portuguesa do arquivo. A telemetria mede o uso dos produtos da Microsoft e não se compara com pesquisas como a TIC.
- **Quem usa (tela 3).** Com o resto do perfil igual, sem diferença conclusiva: sexo, região e cor ou raça (sem ajuste, pessoas pretas e pardas usam menos; a diferença acompanha classe, escolaridade e área, que também são desigualdades raciais). Só aparecem efeitos significativos após correção de Holm (17 testes); os intervalos de 95% e os percentuais sem ajuste estão na dica de cada barra. Associação, não causa. O modelo usa 16 anos ou mais; o pré-registrado, com 10 a 15 anos, está no [notebook 03](notebooks/03_quem_usa_no_brasil.ipynb).
- **Quem não usa (tela 4).** Todos os valores da tela passam na regra do projeto (n ≥ 300 e margem ≤ ±7,5 pontos). Na dica de cada barra: margem, definição e o valor entre quem trabalha (inclui autônomos e empregadores). A base não identifica o motivo principal, e pode haver tendência a responder "sim" a vários itens.
- **Empresas (tela 5).** Nos rótulos, variação conclusiva em roxo e dentro da margem em malva; a barra roxa é a maior de cada recorte. Variação conclusiva: maior que a margem da diferença, √(m₂₀₂₄² + m₂₀₂₅²). Construção (+5,2 contra ±4,6) é a variação conclusiva mais perto da margem. Serviços (3 setores): sem conclusão sobre eles; dado publicado pelo Cetic, sem reprodução (2025): transporte 16,5%; imobiliárias, profissionais e administrativas 24,3%; artes e outros serviços 18,7%.

## Limitações
- **Três fontes, três medidas.** A Microsoft mede o uso dos seus produtos (telemetria), não faz pesquisa e não tem margem de erro; as TIC são pesquisas amostrais. Os números não se comparam entre si.
- **Pessoas: um só ano.** A TIC Domicílios tem um só ano com a pergunta de IA (2025): ainda não dá para dizer se o uso avança entre as pessoas.
- **Associação, não causa.** Os efeitos da tela 3 comparam pessoas de perfil parecido; não dizem que a escolaridade ou a idade causam o uso.
- **Cor ou raça:** sem diferença após o ajuste; sem ajuste, pessoas pretas e pardas usam menos. A diferença acompanha classe, escolaridade e área, que também são desigualdades raciais.
- **Empresas: só quem tem TI.** A pergunta de IA da TIC Empresas é feita só a empresas com área ou especialista de TI.
- **Fatores de variância da TIC Empresas provisórios** (1,1534 em 2024 e 1,1745 em 2025), até a resposta do Cetic. O da TIC Domicílios (1,3009) foi confirmado pelo Cetic.br.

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

## Próximos passos
- **Modelos de IA mais usados:** com fonte a definir.
- **Comparação com a Europa.**
- **Avanço entre as pessoas:** medir com a TIC Domicílios 2026.
- **IA e mercado de trabalho:** OIT × PNAD.
- **Fatores de variância da TIC Empresas:** atualizar quando o Cetic responder (1,1534 em 2024 e 1,1745 em 2025).

## Documentação
- [docs/dicionario_de_dados.md](docs/dicionario_de_dados.md): tabelas, colunas e marts.
- [docs/medidas.md](docs/medidas.md): definições das medidas e dos universos.
- [docs/glossario.md](docs/glossario.md): termos usados no painel.
- [docs/go_no_go.md](docs/go_no_go.md): regra de grupos pequenos e decisões de corte.
- [docs/referencias.md](docs/referencias.md) e [docs/licencas.md](docs/licencas.md): fontes e licenças.
- [docs/diario.md](docs/diario.md): o que foi feito em cada sessão.

## Fonte e licença
- **Dados:**
  - Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, microdados de indivíduos v1.1, e Pesquisa TIC Empresas 2024 e 2025 (tabelas e arquivo `tic_empresas_{ano}_pós_cec_base_de_microdados.zip`) — licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Download em [cetic.br/pt/microdados](https://cetic.br/pt/microdados/).
  - Microsoft AI Economy Institute, [AI Diffusion Report](https://github.com/microsoft/ai-diffusion-report), atualização do 2º trimestre de 2026 — licença MIT.
  - Os dados brutos não estão neste repositório; só os marts agregados em `data/marts/`.
- **Código:** licença [MIT](LICENSE).

## Autor
Pedro Christo Reis · [LinkedIn](https://www.linkedin.com/in/pedro-christo-reis-9001b62b4/)
