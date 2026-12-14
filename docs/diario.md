# Diário do projeto

## 10/12/2026 — Fase 0 (preparação)

**Feito**
- Estrutura de pastas criada (`data/{raw,processed,marts}`, `docs/img`, `src`, `sql`, `excel`, `notebooks`, `powerbi/fundos`).
- `docs/go_no_go.md` no lugar (renomeado de `docs_go_no_go.md.md`).
- Git iniciado (branch `main`), `.gitignore` excluindo `.venv/`, `data/raw/` e `data/processed/`.
- Ambiente virtual `.venv` com Python 3.14.6; `requirements.txt` com versões fixadas.
- Teste de pronto: `python -c "import duckdb, pandas, statsmodels"` → ok.

**Onde paramos:** Fase 0 concluída.

## 10/12/2026 — Decisão de escopo

- Projeto enxuto: sai a Análise C (vira contexto citado da OIT), a Epoch (vira contexto citado do AI Index) e a Fase 5 entra na Fase 4. Detalhes e motivos em `docs/go_no_go.md`.
- Ficam: Análise A (Microsoft + Banco Mundial), Análise B (TIC Domicílios), Empresas (TIC Empresas × Eurostat). 4 telas; 7 a 8 semanas.
- Ordem: Análise B primeiro, publicada no GitHub assim que pronta.

**Próximo passo:** ~~aprovar o cronograma revisado da Fase 1.~~ Aprovado.

## 10/12/2026 — Fase 1, sessão 1 (TIC Domicílios)

**Feito**
- TIC 2026 ainda em campo → usar 2025 v1.1. Download direto do CSV funciona do computador local (o bloqueio era só do ambiente anterior).
- Baixados CSV, dicionário v1.1, tabelas publicadas e relatório metodológico para `data/raw/tic_domicilios_2025/`.
- Rótulos confirmados; `docs/dicionario_de_dados.md` criado (parte TIC).
- **Correção:** o denominador certo é `C3 == 1`, não `C13A != 99`. Proporções agora batem com a M1 publicada (32,50%).
- Margens: fator 1,3009 na variância reproduz a M1; origem ainda não explicada.
- Consequência: RS não passa na regra (±8,2) → usar Região Sul.

**Onde paramos:** pendentes (1) origem do fator 1,3009; (2) denominador da M2 (finalidade).

**Próximo passo:** ~~decidir sobre o fator e seguir para a sessão 2 (Microsoft + Banco Mundial).~~ Ver escopo v6.

## 10/12/2026 — Decisão de escopo v6

- Projeto passa a usar só a TIC Domicílios 2025. Título: "Quem usa IA no Brasil, e o que falta para o resto usar". Cliente: RH de empresa média (programa de capacitação em IA).
- Microsoft só como número de contexto (20,2%, 58º de 147). Saem Análise A, empresas e fontes citadas → "próximos passos" no README.
- 5 perguntas, 3 telas. Regra para grupos pequenos e fator 1,3009 (provisório) continuam. Detalhes em `docs/go_no_go.md`.
- Nova sessão 2: variável de ocupação, denominador da M2, licenças e glossário; depois, rascunho do e-mail ao Cetic.

## 10/12/2026 — Fase 1, sessão 2

**Feito**
- M2 e M3 reproduzidas: universo do Cetic é `C13A == 1` / `C13A == 0` sem filtrar `C3` (inconsistente com a M1). Decisão: análise própria usa `C3 == 1` em tudo.
- Fator 1,3009 confirmado também em M2, M3 e na força de trabalho da M1.
- Trabalho: não há variável de ocupação (CBO); há `PEA`, `OCUP_12` e `TIPO_OCUP`. Ocupados (`PEA` 1–3): n = 10.723, 39,0% ± 3,1 → passa na regra.
- `docs/licencas.md` (TIC: CC BY 4.0 conferida no site) e `docs/glossario.md` criados.
- E-mail ao Cetic redigido para revisão.

**Onde paramos:** Fase 1 praticamente fechada. Falta: Pedro revisar e enviar o e-mail; `docs/medidas.md` (agora curto, uma só base + o número da Microsoft); aprovação final da Fase 1.

**Próximo passo:** ~~escrever `medidas.md`, apresentar o pacote da Fase 1 para aprovação e criar o repositório público.~~

## 10/12/2026 — Fechamento da Fase 1

- Fase 1 aprovada. `docs/medidas.md` e README provisório escritos.
- Conferido no código: o fator 1,3009 vem de `Σ(θᵣ − θ̄)² / (R − 1)` (centrado na média das réplicas). E-mail ao Cetic ajustado para citar também a variante "/R centrada na estimativa" (fator ≈ 1,299).
- Repositório público: `pedrodalapacha/quem-usa-ia-no-brasil` (pasta local continua `ia-no-mundo`). `gh` não instalado → Pedro cria o repositório vazio no GitHub; o push é feito daqui.

**Próximo passo:** ~~Fase 2 (coleta): `src/coleta_tic.py`~~ feito.

## 10/12/2026 — Fase 2 (coleta), início

- Repositório público `pedrodalapacha/quem-usa-ia-no-brasil` no ar; LICENSE MIT; README provisório curto (aguardando OK de Pedro para push).
- `src/coleta_tic.py`: baixa CSV, dicionário, tabelas (extrai o ZIP) e relatório; confere o tamanho da v1.1; grava `manifesto.json` com data, bytes e SHA-256.
- Teste do zero (`--forcar`): os 4 arquivos baixados; CSV idêntico ao usado na Fase 1 (SHA-256 9039374115…a469).

**Próximo passo:** ~~`docs/referencias.md`~~ feito e publicado. **Fase 2 fechada.**

## 10/12/2026 — Fase 3 (tratamento e perfil)

**Feito**
- `src/estimativas.py`: função documentada de proporção ponderada com margem por pesos replicados (fator 1,3009) e marcação da regra para grupos pequenos.
- `src/tratamento_tic.py`: lê o CSV, rotula pelo dicionário, cria `usuario_internet`, `usa_ia`, `classe_3`, `ocupado`, `C13B_*_sim`, `C13C_*_sim`; grava `data/processed/tic_individuos.parquet` (24.535 × 256); 10 conferências embutidas, incluindo proporção **e** margem da M1 (32,4990 ± 2,0741).
- `docs/perfil_dos_dados.md` gerado pelo script. Margens por grupo coincidem com as da M1 publicada.

**Achados**
- Tamanho efetivo de amostra (Kish) = 2.374 (10% de 24.535): pesos muito desiguais; os 5 maiores são de SP urbano (Sudeste sub-representado na amostra).
- Regra: n ≥ 300 não basta. Cor ou raça amarela (n = 445, ±13,0), indígena (n = 301, ±14,1) e "não respondeu" (±14,6) falham pela margem → só no apêndice, "amostra insuficiente". Classe A só como A+B.
- Base sem estrato/UPA: na Fase 6, o erro padrão da regressão logística virá de reajustar o modelo com as 200 réplicas.

- Perfil público mostra os maiores pesos só de forma agregada (região, área, faixa de idade); o detalhe fica em `data/processed/pesos_extremos_detalhe.csv`, fora do Git.
- Relatório final: incluir a frase sobre indígenas e amarelos no apêndice por margem > ±7,5, não por falta de interesse (registrado em `go_no_go.md`).

**Onde paramos:** Fase 3 pronta e publicada.

**Próximo passo:** ~~OK de Pedro para push; depois Fase 4~~ feito.

## 10/12/2026 — Fase 4 (SQL + conferência em Excel)

**Feito**
- `sql/00_base.sql`: visão `pessoas`, tabela `dimensoes` (formato longo, 12 recortes) e macro `estimar()` (proporção, margem por pesos replicados com função de janela, regra para grupos pequenos).
- `sql/01`–`04`: uma consulta por pergunta (P1 uso de IA, P3 finalidade, P4 motivos, P5 ocupados) → `data/marts/*.parquet`. `sql/05`: conferência com o universo do Cetic.
- `src/rodar_sql.py`: roda tudo, confere junções (sem explosão de linhas), 200 réplicas por grupo, SQL × Python (diferença máx. 3,4e-13) e gera `excel/conferencia.xlsx` (fórmulas de diferença e situação).
- Conferência: 340 células de M1/M2/M3 → 268 idênticas, 72 só arredondamento (o Cetic grava alguns valores com menos casas), 0 divergentes.

**Achados técnicos**
- DuckDB 2.0: relações não têm mais `fetchone()`; e o resultado de `execute()` precisa ser consumido inteiro.
- Grupos minúsculos (analfabetos que usaram IA, n = 2) têm réplicas sem ninguém sorteado (0/0): tratadas como réplica inválida, em SQL e em Python. Nenhum desses grupos passa na regra.
- As tabelas publicadas usam "-" para não resposta ao item (4 células, identidade de gênero "Travesti" na M2).

**Decisões de Pedro (10/12/2026)**
- Marts e `excel/conferencia.xlsx` versionados (só agregados por grupo; menor grupo n = 2, o mesmo publicado pelo Cetic na M2). Licença CC BY 4.0 registrada em `licencas.md`.
- Classificação das barreiras registrada em `go_no_go.md` (commit 0698ab0, 16:29) **antes** de calcular. `sql/06_barreiras.sql`: indicador "tem barreira treinável" (B ou C), privacidade à parte, e divisão sem sobreposição em 4 categorias (a 4ª, "nenhuma de A, B ou C", é residual para somar 100%).
- Total (usuários de internet que não usaram IA, n = 13.279): tem barreira treinável 66,3% ± 2,9; só treináveis 18,6% ± 1,9; mistas 47,7% ± 3,0; só falta de interesse 28,6% ± 2,7; nenhuma de A/B/C 5,1% ± 1,1; privacidade 63,3% ± 2,3.

**Onde paramos:** Fase 4 fechada e publicada.

**Próximo passo:** Fase 6 (análises), começando pela explicação de regressão logística ponderada e efeitos marginais.


### 10/12/2026 — Fase 6, especificação da pergunta 2

- Pedro aprovou a especificação do modelo com três ajustes: lista exata dos efeitos marginais, sensibilidade sem o fator 1,3009 e nota de mediação de "ocupado".
- Registrada em `go_no_go.md` **antes** de rodar: 18 efeitos marginais no modelo principal, Holm sobre 18 (a proposta anterior dizia 15, contagem errada).
- Robustez: modelo só com ocupados (16 efeitos; 10–15 anos junta com 16–24, porque só 175 ocupados nessa faixa) e modelo sem "ocupado" (17 efeitos).
- Só foram olhadas contagens por categoria, nenhum resultado de uso de IA.

**Próximo passo:** notebook `notebooks/03_quem_usa_no_brasil.ipynb`.


### 10/12/2026 — Fase 6, notebook da análise

- `src/modelo_logit.py`: logística ponderada (GLM binomial), AME por previsão contrafactual, 200 reajustes com os pesos de réplica, Holm, sensibilidade sem o fator e comparação de mediação.
- `notebooks/03_quem_usa_no_brasil.ipynb`: as 5 perguntas, executado sem erros (~2 min). Saídas: `data/marts/efeitos_marginais.parquet` (só agregados) e `docs/img/p2_efeitos_marginais.png`.
- Resultados do modelo principal (n = 18.045, 18 efeitos, Holm): 11 significativos. Superior vs médio +27,0 (±4,8); 60+ vs 25–34 −29,0 (±5,3); DE vs C −9,4 (±3,7); rural −7,0 (±4,0); ocupado +7,3 (±4,1). Sexo, região e cor ou raça: não conclusivos.
- Sensibilidade sem o fator: nada muda no principal; no modelo só de ocupados, A+B vs C e Sul vs Sudeste mudariam, e ficam como não conclusivos.
- Mediação: "ocupado" absorve 1,2 ponto (±0,9) do efeito do superior, cerca de 4%.
- Ressalva nova: o efeito ajustado de 10–15 anos (+25,9) inverte o bruto (−4,6) porque quase todos estão no fundamental pela idade; marcado no gráfico e no texto, fora da recomendação.
- `nbformat` e `nbclient` adicionados ao `requirements.txt` para executar o notebook pelo terminal.

**Próximo passo:** Fase 7 (Power BI, 3 telas), começando pela prévia de uma tela para aprovação.

### 10/12/2026 — Pós-hoc 16+ e cor ou raça

- Push dos 4 commits aprovado e feito (`3b18912..722d41a`).
- Pedro pediu uma análise **pós-hoc** só com 16 anos ou mais, por causa da faixa de 10–15. Motivo e critério de "mudança relevante" foram registrados e commitados antes de rodar (`ad4aece`).
- Resultado: mudança relevante. A+B vs C, rural e ocupado deixam de ser significativos após Holm; nenhum efeito variou 3 pontos ou mais (máximo 1,9). As recomendações ao RH passam a usar o modelo de 16+, e o notebook diz isso.
- Cor ou raça: o notebook mostra a diferença bruta (−6,9 pretos, −7,4 pardos) e a ajustada (+0,3 e −1,9, não conclusivas). O texto explica que a diferença acompanha classe, escolaridade e área, que também são desigualdades raciais; não diz que cor ou raça "não influencia". Requisito registrado para o relatório.
- Gráficos: rodapé agora explica que o intervalo é de 95% sem correção e a cor usa Holm (por isso um intervalo que não cruza o zero pode estar vazado). Novo gráfico do 16+.
- `modelo_logit.py` ganhou a opção `so_16_mais`; o mart `efeitos_marginais` tem agora 4 modelos.

**Próximo passo:** Fase 7, prévia de uma tela do Power BI.

### 10/12/2026 — Fase 7, painel

- O painel passou a ter 5 telas em storytelling: introdução, quem usa, o que pesa mais (modelo 16+), o que falta e conclusão. Registrado em `go_no_go.md`.
- Paleta "Ipê": fundo Nuvem `#F6F5FB`, destaque único Ipê-roxo `#6C4CF0`, Neblina `#A8A3BE` com rótulo direto. Validador de daltonismo: a separação passa; a croma da Neblina reprova, mas o teste é para paletas categóricas e ela é o neutro intencional. Registrado.
- Tela 4 aprovada depois de 5 versões; guardadas só a v1 (o "antes", para o README) e a final.
- Próximo passo: prévias das telas 1, 2, 3 e 5.
### 10/12/2026 — Fase 7, montagem do PBIP

- Prévias finais das 5 telas aprovadas e commitadas. A tela 4 ganhou o fato "32% × 11%" (só barreiras treináveis, 60+ × 25–34, todos que não usam). A recomendação 3 cita os 41% de 25 a 34 anos.
- `src/gerar_pbip.py` gera o projeto do Power BI em texto: modelo semântico (TMDL) e relatório (PBIR).
  - O parâmetro `PastaDados` tem um caminho de exemplo neutro. Cada um aponta para a própria pasta `data\marts\`, sem commitar o caminho local.
  - Tabelas: Uso (todos + ocupados), Barreiras, Efeitos (modelo 16+), dois segmentadores desconectados e uma tabela de 41 medidas.
  - As medidas devolvem vazio quando o valor não passa na regra.
  - Títulos dinâmicos: tela 2 (linha 2 e subtítulo) e tela 4 ("Dois em cada três", "1 em cada N", rodapé).
  - Dicas de ferramenta: margem ou intervalo em cada barra, definição de cada categoria na tela 4 e uma página de dica "por idade" ligada ao fato 32% × 11%.
  - Tema Ipê registrado como tema personalizado.
- Ainda não aberto no Power BI Desktop. Pontos que podem precisar de ajuste manual: segmentador em linha, página de dica, formas com título ligado a medida.
- `.pbix`, `cache.abf` e `localSettings.json` fora do Git; só o formato texto é versionado.

**Próximo passo:** Pedro abre o `.pbip`, ajusta `PastaDados`, atualiza e informa erros; depois, relatório final e README.

### 10/12/2026 — Correções depois do primeiro teste no Desktop

- Erro na tela 4: `ROUND` recebia uma divisão por vazio. As duas medidas que dividem passaram a usar `DIVIDE`. Revisei as 41 medidas: todas as de texto mostram um texto neutro ("—" ou uma frase genérica) quando o número está vazio.
- Telas 2, 3 e 4 vazias e segmentadores sem itens: sinal de que a atualização falhou e nenhuma tabela carregou. Suspeito principal: o mart `efeitos_marginais` era gravado pelo pandas com texto `large_string` (parquet 2.6), enquanto os outros, gravados pelo DuckDB, usam `string`.
  - O notebook passou a gravar o mart pelo DuckDB. Regravei o arquivo atual; os dados são idênticos.
  - As consultas aceitam `PastaDados` com ou sem a barra final.
- O gerador não sobrescreve mais o `expressions.tmdl`, que fica com o caminho local protegido por `--skip-worktree`.
- Números grandes em fonte serifada: cartões e títulos dinâmicos usam Segoe UI no formato com fontes de reserva, e o tema usa Segoe UI.

### 11/12/2026 — Dica "barreiras por idade"

- Pedro confirmou que os números da dica batem no Desktop.
- Ajustes:
  - Sem a faixa de 10 a 15 anos: nova coluna `faixa`, só 16+.
  - Medidas renomeadas para "Só barreiras treináveis" (roxo) e "Só falta de interesse" (Neblina). A legenda técnica saiu e entrou uma chave com o quadrado na cor da série e o nome em tinta, porque a Neblina não tem contraste para texto.
  - Onde a faixa não passa na regra (16 a 24, só falta de interesse), a medida devolve 0 e um formato dinâmico escreve "amostra insuficiente" no rótulo.
  - Página de 480×320 para 560×420, com barras mais altas.

### 11/12/2026 — Desktop sobrescreveu as correções; tela 3

- O Desktop, aberto desde o primeiro teste, salvou a versão antiga do modelo e do relatório por cima das correções (DIVIDE, textos neutros, fonte, dica por idade). Nada era edição manual: só a versão antiga regravada, mais o segmentador salvo com "Todos", que passou a ser o padrão do gerador. O PBIP foi regerado a partir de `src/gerar_pbip.py`.
- Tela 3: `MAX` não aceita coluna booleana. "Cor efeito" passou a usar `MAXX(Efeitos, INT(Efeitos[destaque])) = 1`. Era o único `MAX`/`MIN` sobre booleano no modelo.
- Fatos de apoio da tela 4 em branco e título "Três em cada cinco" com "Todos": um clique numa barra filtrava a categoria, e a medida ficava vazia, o que caía no último caso do `SWITCH`. Correções:
  - os números fixos usam `REMOVEFILTERS`;
  - clicar num gráfico de barras não filtra mais os outros visuais da página;
  - os segmentadores abrem com "Todos" selecionado.
- Regra de trabalho: fechar o Desktop antes de regerar o PBIP e abrir de novo depois. Salvar numa sessão antiga sobrescreve tudo.

### 11/12/2026 — Ferramentas da Microsoft para Power BI

- Instaladas fora do repositório:
  - as skills `semantic-model-authoring` e `powerbi-report-cli` e o `common` do repositório microsoft/skills-for-fabric, em `~/.claude/`;
  - o conector `powerbi-modeling` (MCP) no escopo do usuário;
  - o CLI `@microsoft/powerbi-report-authoring-cli` 0.5.0.
- `powerbi-report-author validate` achou 4 erros e 35 avisos. Correções no gerador:
  - `$schema` no `.pbip` e no `definition.pbir`;
  - dica de ferramenta de página com tipo `Canvas` em vez de `ReportPage`;
  - caixas de texto com altura mínima para a fonte;
  - tema com nome igual ao arquivo, `Ipe-<código>.json`. O código vem do conteúdo: o Desktop guarda o tema em cache pelo nome, e o código evita que ele use um tema antigo (provável causa da fonte que não mudava).
- Resultado: 0 erros e 0 avisos. Faltam o teste das medidas com o modelo aberto e os prints das páginas.

### 11/12/2026 — Teste das medidas; escopo v7; go/no-go da TIC Empresas

- **Teste das medidas** com o modelo aberto no Desktop, via conector `powerbi-modeling`, só leitura:
  - as 41 medidas estão sem erro;
  - as telas 2, 3 e 4 e a dica por idade conferem com os números das análises em todos os cortes do segmentador;
  - clicar numa barra não apaga mais os fatos nem o título.
- **Prints das páginas:** pendentes. O Desktop está com alterações não salvas, e a ferramenta de prévia não recarrega nesse estado.
- **Escopo v7:** panorama em 3 capítulos. Mundo (Microsoft), Brasil pessoas (TIC Domicílios, sem o enquadramento de RH) e Brasil empresas (TIC Empresas). Detalhes em `go_no_go.md`.
- **Go/no-go da TIC Empresas:** GO com condições.
  - Não há microdados por empresa, só tabelas.
  - A pergunta H9 é a mesma em 2024 e 2025.
  - Os 16 recortes têm margem de até ±6,6 pp.
  - O n por setor não é publicado, e a regra n ≥ 300 depende de decisão de Pedro.
  - O uso de IA passou de 12,9% para 17,5%, além da margem. Cresceram também 10–49 pessoas, 250+, Norte, Sudeste, Construção, Comércio e Informação e comunicação.

### 11/12/2026 — Regra para tabelas publicadas; base por empresa da TIC Empresas

- **Decisão de Pedro:** nas tabelas do Cetic, um recorte só aparece sozinho com margem ≤ ±7,5 pp e margem ≤ metade do valor. O n efetivo fica fora das telas. Todos os recortes do H9 passam.
- **Margem do crescimento:** confirmada como √(m₂₀₂₄² + m₂₀₂₅²), nada a refazer. Com a soma das margens, Construção e Informação e comunicação deixariam de "crescer".
- **Achado: existe base por empresa** (`pós_cec_base_de_microdados`), com H9, peso e 200 réplicas, em 6 mercados.
  - Reproduz as tabelas do mesmo arquivo: proporção até 0,005 pp; margem com fator constante de 1,1534 (2024) e 1,1745 (2025).
  - Todos os recortes têm n ≥ 300 (o menor é 343).
  - O go/no-go antigo dizia que não havia microdados; foi corrigido.
- **Código:**
  - `src/coleta_tic.py` baixa a TIC Empresas 2024 e 2025 com SHA-256 por arquivo (`--base empresas`);
  - `src/emp_gonogo.py` saiu do rascunho para o repositório, lendo de `data/raw/`.
- **Ressalva da H9 junto de cada número do capítulo 3**, não só na nota (decisão de Pedro).
- **Pendente:** Pedro escolher a fonte do capítulo 3: tabelas publicadas (8 mercados) ou base por empresa (6 mercados, reproduzível).

### 11/12/2026 — Fonte do capítulo 3; notebook 04; prints do painel

- **Decisão de Pedro:** a base por empresa (arquivo `tic_empresas_{ano}_pós_cec_base_de_microdados.zip`) é a fonte principal do capítulo 3, com 6 mercados.
  - Os três mercados agrupados em "Serviços" só aparecem em nota ou dica, rotulados "dado publicado pelo Cetic, sem reprodução", sem conclusão.
  - O arquivo é citado pelo nome exato; o projeto não interpreta a sigla. O texto passou a dizer "base por empresa".
- **Fatores 1,1534 (2024) e 1,1745 (2025): provisórios.** O notebook `04_ia_nas_empresas.ipynb` mostra o efeito na margem do crescimento.
  - Sem eles, a margem cai cerca de 7,4%; com 1,3009, sobe cerca de 6%.
  - Nenhuma conclusão muda. O mais perto do limite é Construção (+5,2 contra ±4,6).
- **Prints do painel** (Desktop salvo por Pedro):
  - O salvamento só regravou o formato dos arquivos (lineageTag, ordem dos campos, esquema). Nenhuma correção foi desfeita.
  - Os 6 prints mostraram três defeitos:
    - "+42 pont…" cortado na tela 2;
    - "66.3%" com ponto decimal na tela 4;
    - rótulos que somem na dica por idade.
  - Correções no gerador:
    - cartão mais largo;
    - fatos como texto com `FORMAT`;
    - dica mais alta;
    - "*" na faixa que não passa na regra, vindo dos dados.
  - A validação deu 0 erros, e o recarregamento com modelo funcionou.
  - A atualização dos dados pelo conector MCP ficou presa no Desktop por 30 minutos, e uma consulta DAX também. Pendente: Pedro atualizar no Desktop para tirar os prints finais.
- **Prints finais** (Pedro reiniciou o Desktop, atualizou os dados e salvou):
  - A dica por idade mostra "16 a 24 *", a nota de amostra insuficiente e todos os rótulos. A tela 2 mostra "+42 pontos" inteiro.
  - O cartão com texto formatado por `FORMAT` continuou com ponto decimal ("66.3%"). Os dois fatos da tela 4 passaram a ser título dinâmico, que mostra "66,3%" e "63,3%".
  - Os fatos foram alinhados à coluna (x=57). O último print confirmou o alinhamento.
  - Lição: depois de cada salvamento no Desktop, rodar o gerador de novo, porque o Desktop regrava o PBIP com a versão que tem na memória.
  - O conector MCP não foi mais usado para atualizar dados. Quem atualiza é Pedro, no Desktop.

### 11/12/2026 — Backup, roteiro v7 aprovado com ajustes, coleta da Microsoft e prévias

- **Backup:** os 11 commits locais foram para o branch `wip-panorama` no GitHub; o `main` remoto não mudou. Antes, `git ls-files` e varredura sem caminho local do usuário nem dado bruto.
- **Roteiro v7 aprovado por Pedro, com ajustes:** 6 telas (Introdução, Mundo, Quem usa, Quem não usa, Empresas, Conclusão).
- **Microsoft AI Diffusion:** `src/coleta_tic.py --base microsoft` baixa o CSV por país e o relatório do 2º trimestre de 2026, com endereços presos ao commit 507c316 e SHA-256.
  - O CSV não tem linha do mundo. O valor "World 18,8%" vem da tabela por região do relatório (ponderado pela população de 15 a 64 anos). A média simples dos 147 países seria 19,9%; a mediana, 15,4%.
  - Conferidos: Brasil 20,2% (58º de 147); Argentina 23,4; Chile 24,0; Colômbia 25,9; Uruguai 25,7; México 21,4.
  - Achado: entre os 19 países de língua espanhola ou portuguesa do arquivo, o Brasil é o 10º. Fica atrás dos cinco citados, mas à frente de Peru, Bolívia, Paraguai e Venezuela, que também fazem fronteira. "Atrás dos vizinhos" não vale para todos os vizinhos; a prévia usa "no meio da América Latina" e a decisão fica com Pedro.
- **Prévias** das telas 1, 2, 3, 5 (três estados do seletor) e 6 feitas em matplotlib, no rascunho, para aprovação. Nada foi montado no Power BI.

### 11/12/2026 — Painel v7 montado no Power BI (6 telas)

- **Decisões de Pedro aplicadas:**
  - Sem segmentador nas telas 3 e 4: os números são sempre de todos os usuários de internet. O recorte de quem trabalha ficou só na dica das barras da tela 4, com o rótulo "Entre quem trabalha" (inclui autônomos e empregadores).
  - Nenhuma menção ao RH, a programa, treinamento ou capacitação nos títulos, rodapés, notas, README e glossário. "Barreira treinável" virou "não conhecer ou não saber usar".
  - Tela 2: "O Brasil está acima da média mundial, mas no meio da América Latina", com o empate com Equador (20,3) e El Salvador (20,1) nos fatos.
  - Tela 5: só a barra de Informação e comunicação em roxo; a variação conclusiva aparece em roxo no rótulo. Ressalva da H9 no subtítulo e junto do número grande; asterisco nos fatos. "Serviços*" virou "Serviços (3 setores)" para o asterisco ter um só sentido.
  - Tela 6: síntese "A IA se espalha rápido, mas alcança mais quem já tem mais escolaridade e as empresas maiores".
- **Código:**
  - `src/marts_panorama.py` grava `microsoft_ai_diffusion.parquet` (147 economias e o mundo) e `empresas_uso_ia.parquet` (setor, porte e região, 2024 e 2025).
  - `src/gerar_pbip.py` reescrito para as 6 telas. Tabelas novas: Mundo, Empresas e Recorte (parâmetro de campo Setor | Porte | Região). Saíram Uso, Segmento e Segmento T2.
  - O rótulo das barras da tela 5 usa formato dinâmico (% de 2025 e a variação com a margem, texto já em português no mart).
  - Nota da tela 5: Construção é "a variação conclusiva mais perto da margem". Somando as margens, Comércio e Informação e comunicação também deixariam de ser conclusivas; por isso a nota não diz que só Construção mudaria.
- **Verificação:** validação com 0 erros; recarga do modelo; Pedro atualizou os dados no Desktop e salvou; prints das 6 telas e da dica conferidos.
- **Pendente:**
  - Porte e Região do seletor não foram conferidos por print. Gerei o painel com outro padrão, mas a recarga não mudou a seleção.
  - Um encadeamento de comandos recarregou o Desktop com `hasUnsavedChanges: true` (o filtro por texto não parou a sequência). Não havia edição de Pedro pendente. Daqui em diante, a recarga só segue com o status conferido num passo separado.
  - A faixa "tabelas calculadas precisam ser atualizadas" continua no Desktop: Pedro clica em "Atualizar agora" e salva.

## 11/12/2026 — Fontes e contraste do ajuste manual levados ao gerador

**O que foi feito**
- O Pedro ajustou à mão no Desktop: tirou o indicador "x de 6" e aumentou as fontes. Por tipo de texto: subtítulo 16pt, rótulo de seção 16pt, texto de apoio e fatos 16pt, notas e fontes 14pt, eixo e itens do seletor 16, rótulos de dados 15, número de contexto da tela 3 32pt. As cores dos textos não mudaram no arquivo.
- Os tamanhos viraram constantes no `gerar_pbip.py` (T_SUB, T_ROT, T_CORPO, T_NOTA, T_EIXO, T_DADOS) e entraram no tema. As posições ajustadas à mão ficam em POSICAO_MANUAL.
- O gerador agora para se houver texto em Neblina (#A8A3BE, contraste de 2,2:1) e confere se o cinza das notas (#5F5A78) tem pelo menos 4,5:1 sobre #F6F5FB (tem 6,0:1). Os números do índice da tela 1 saíram da Neblina.
- Barra roxa na tela 5: passou a ser a maior de cada recorte (Informação e comunicação, 250 ou mais pessoas, Norte), como o Pedro marcou à mão.
- Ajustes pendentes:
  - o botão "próxima →" não aparecia: o texto do botão precisa de duas entradas (`show` sem seletor; estilo com o seletor `default`) e da forma (`tileShape`);
  - link clicável para o GitHub no rodapé da tela 6;
  - índice da tela 1 clicável, com botões transparentes;
  - composição de "Serviços (3 setores)" na dica da barra;
  - a página de dica já estava oculta no modo de leitura.
- Com 14pt, as notas das telas 1 a 5 ficavam com barra de rolagem: as caixas ganharam altura e os gráficos encolheram de 20 a 40 px.

**Como verificar**
- A comparação entre o arquivo gerado e a cópia salva pelo Pedro, visual por visual, deu igual. Sobraram só o ruído do Desktop e as mudanças intencionais listadas acima.
- `powerbi-report-author validate`: 0 erros; 35 avisos de altura de caixa, nas alturas que o Pedro deixou. Os prints não mostram barra de rolagem.
- Prints das 6 telas conferidos depois da recarga.

## 11/12/2026 — Revisão dos prints v7_r3 (telas 3 a 6)

**O que foi feito**
- **Tela 3:** sinal de menos tipográfico (−, U+2212) no formato dos efeitos e dos intervalos de confiança.
- **Tela 4:** o 18,6% passou de cartão (centralizado) a texto ligado à medida "T4 só conhecer texto", alinhado à esquerda como o +28,0.
- **Tela 5:**
  - o aviso da H9 ficou só no subtítulo;
  - saíram os asteriscos e a nota com asterisco;
  - o fato de apoio passou a ser "14,9% · empresas de 10 a 49 pessoas, 2025 (±1,9)";
  - o texto do número grande ficou "usaram IA em 2025 (±3,8)." (o 14,9% foi para o fato);
  - o rótulo virou "EMPRESAS COM 250 PESSOAS OU MAIS" e o porte no mart virou "250 pessoas ou mais";
  - o "+4,5 ±2,3" ficou alinhado à esquerda.
- **Seletor da tela 5:** testei o seletor de botões (`advancedSlicerVisual`), com sublinhado roxo no item selecionado. Saiu quebrado e o Pedro preferiu o seletor clássico de antes, que voltou. Com ele, o item selecionado continua com o cinza-padrão.
- **Tela 6:** o link do GitHub virou um botão "→" em Ipê-roxo (WebUrl), no estilo dos outros links do rodapé.
- **Busca pelo rótulo antigo do porte:**
  - só a medida "Cor barra T5" usava o texto, e foi corrigida no gerador;
  - "pessoas ocupadas" fica como rótulo original do Cetic no mart e como definição do universo nos docs;
  - o `docs/dicionario_de_dados.md` ganhou a seção dos marts do panorama.

**Como verificar**
- `validate`: 0 erros.
- Comparação com a cópia salva pelo Pedro: nenhuma edição manual perdida.
- Prints das telas 3 a 6 conferidos depois da atualização dos dados.

## 11/12/2026 — Paleta Ipê quente em todas as telas

**O que foi feito**
- Prévia da tela 2 (PNG, fora do repositório) aprovada pelo Pedro; os commits até `c886ffa` foram para o `wip-panorama`.
- Paleta no `gerar_pbip.py` e no tema:
  - fundo #FFFAF3, um tom quase branco derivado de #FFDBAE;
  - título (linha 1), números de apoio e corpo em ameixa #3D1C5C;
  - subtítulos, rótulos de seção, filetes e notas em malva #84618F;
  - Ipê-roxo #6C4CF0 só na 2ª linha do título, no número grande, nas barras e rótulos que provam o título e no texto dos links;
  - links com sublinhado em pêssego #FFC08A (uma forma de 3 px sob o texto, com a largura medida pela Segoe UI);
  - barras comuns em Neblina; coral #E8694A (3:1) só na barra "Mundo" da tela 2, e a nota passou a dizer "barra coral".
- Regra no gerador (`cor_de_texto`): nenhum texto em Neblina, coral ou pêssego, e todo texto com pelo menos 4,5:1 sobre o fundo. Vale para caixas de texto, títulos ligados a medida, cartões e a medida de cor dos rótulos da tela 5.
- Os filetes saíam na 1ª cor do tema porque a cor da forma só vale com o seletor "default". Agora levam o seletor e aparecem na cor definida.
- Tela 5: a legenda diz "dentro da margem em malva".

**Contraste sobre #FFFAF3:** ameixa 13,3:1; Ipê-roxo 5,15:1; malva 4,95:1; coral 3,0:1 (marca); Neblina 2,3:1 (marca); pêssego 1,5:1 (marca).

**Limites:** o seletor clássico da tela 5 ignora a cor de fundo dos botões, que ficam brancos, e o item selecionado continua no cinza-padrão.

**Como verificar**
- Antes de gerar: Desktop salvo, e a comparação com a cópia salva mostrou só ruído do Desktop (ordem, aspas, marcas `active`, filtro do seletor reescrito).
- A medida "Uso de IA no 2º tri. de 2026" voltou com `formatString: 0.0"%"`, conferida no TMDL e no modelo aberto.
- "Cor Mundo" devolve #E8694A para "Mundo" no modelo aberto (consulta DAX).
- `validate`: 0 erros e 35 avisos de altura, como antes.

## 12/12/2026 — Telas mais enxutas (ajuste do Pedro no Desktop) e avisos curtos

**O que foi feito**
- O Pedro editou no Desktop e salvou: subtítulos maiores (18 pt na tela 1, 20 pt nas outras), títulos de gráfico em 20 pt, gráficos maiores, rótulos de seção em ameixa e as notas embaixo dos gráficos das telas 2 a 5 removidas (com a legenda de cores da tela 5). Tudo foi levado para o `gerar_pbip.py` e para o tema (rótulos de dados em 16 pt).
- O texto explicativo das notas removidas foi para o README, na nova seção **Método**, com o texto original.
- Avisos que não podem sair, aprovados pelo Pedro, voltaram como uma linha curta em malva no pé da coluna esquerda:
  - tela 2: fonte (licença MIT) e "Telemetria, não pesquisa: não se compara com a TIC.";
  - tela 3: "Associação, não causa.", cor ou raça (sem diferença após o ajuste; sem ajuste, pessoas pretas e pardas usam menos) e fonte (CC BY 4.0);
  - tela 4: fonte (CC BY 4.0);
  - tela 5: "Roxo: variação maior que a margem." e fonte (CC BY 4.0).
- Dica de "Composição" (Serviços, 3 setores): agora traz os valores publicados pelo Cetic (transporte 16,5%; imobiliárias, profissionais e administrativas 24,3%; artes e outros serviços 18,7%).
- Cores decididas pelo Pedro: barra "60 anos ou mais" da tela 3 em Ipê-roxo; "58º de 147" e "32,5%" em ameixa. Regra restaurada no gerador: o coral só existe na medida "Cor Mundo"; o gerador para com erro se o coral aparecer em algum visual.
- Tela 5: números e textos da coluna esquerda alinhados à esquerda, como nas telas 2 e 4.
- Tela 1: as ressalvas a 16 pt e o texto "Um mede pessoas…" ganharam altura; antes cortavam "não tem margem de erro" e "(n = 4.171 empresas em 2025)".

**Como verificar**
- Comparação da cópia salva pelo Pedro com o gerado (cor em minúsculas e valores padrão do tema desconsiderados): só as diferenças intencionais acima e a regravação do seletor da tela 5 pelo Desktop.
- Modelo igual ao salvo, exceto a dica de "Composição"; "Uso de IA no 2º tri. de 2026" com `0.0"%"`.
- `validate`: 0 erros e 30 avisos de altura (sem barra de rolagem nos prints).
- Prints das 6 telas depois da recarga no Desktop.

## 12/12/2026 — Revisão final das telas 3 e 6

**O que foi feito**
- Tela 3: "+28,0" e "32,5%" alinhados à esquerda (x = 57,5), como na tela 5.
- Tela 3: texto do contexto encurtado para "dos usuários de internet usaram IA nos últimos 3 meses (2025, ±2,1; n = 18.045)."; o bloco do 32,5% subiu 8 px e o aviso ficou a ~11 px do texto (medido no print). As caixas se sobrepõem só pela margem interna.
- Tela 6: a nota "Estimativas com margem de 95%…" em 14 pt e malva, como os avisos.

**Como verificar**
- `validate`: 0 erros e 30 avisos de altura.
- Print da tela 3: o aviso aparece inteiro, em 4 linhas, começando por "Associação, não causa."
- `pages.json` com a página ativa na tela 1.

## 12/12/2026 — README da versão final e painel em PDF

**O que foi feito**
- README reescrito: seção "Ferramentas e o que cada uma fez" (Python, SQL, Power BI, Excel, com os nomes dos scripts); prints das telas 1, 3 e 5 em `docs/img/painel_*.png`, com as prévias antigas numa linha "Antes"; link para o painel em PDF (`docs/painel_quem_usa_ia.pdf`).
- "O que já foi feito" virou "Como os números foram validados"; a linha do universo diz que todas as estimativas usam usuários de internet de 10 anos ou mais (`C3 = 1`) e que o modelo da tela 3 e a dica por idade da tela 4 usam 16 anos ou mais; entrou a conferência em Excel.
- Novas seções: Principais resultados, O painel, Limitações (com cor ou raça), Documentação e Autor. Próximos passos: modelos de IA mais usados, Europa, TIC Domicílios 2026, IA e mercado de trabalho (OIT × PNAD) e a resposta do Cetic sobre os fatores.
- O Desktop salvou de novo antes da exportação: só ruído (seletor da tela 5 e página ativa); o projeto foi gerado de novo pelo script.
- PDF do painel montado a partir de prints das 6 telas tirados do Desktop (janela maximizada, Ajustar à página, tela 5 em Setor): página recortada pela sombra da borda, redimensionada para 1920×1080 e gravada com Pillow (1,45 MB; título e autor nos metadados, sem caminho nem e-mail). As 8 primeiras linhas, com a sombra da barra do Desktop sobre a margem vazia, foram pintadas com o fundo #FFFAF3.
- **Pendência:** a exportação nativa para PDF do Desktop encolhe a tela 5. As 6 folhas têm o mesmo tamanho (1476×846 pt), mas o conteúdo da página 5 sai em escala menor (cerca de 45% numa exportação e 88% na outra), encostado no canto superior esquerdo, com uma faixa "Power BI Desktop" por cima na primeira. Nos arquivos, a tela 5 tem 1920×1080 e nenhum visual passa da borda. Suspeita: o seletor (parâmetro de campo). Investigar depois.

**Como verificar**
- Todos os links relativos do README apontam para arquivos que existem.
- O PDF tem 6 páginas de 1440×810 pt, cada uma com uma imagem de 1920×1080, sem a página da dica por idade; os filetes do rodapé caem no mesmo lugar nas 6 (y 998–1000, x 58–1863).

## 12/12/2026 — Publicação no GitHub e perfil

**O que foi feito**
- Push dos 18 commits do `main` local para o `main` do repositório público (`01241db..6c0e7c2`), depois da auditoria: 250 arquivos versionados, `data/raw/` e `data/processed/` só com `.gitkeep`, nenhum `.env` nem `.pbix`, nenhum `C:\Users` no conteúdo dos commits; `expressions.tmdl` continua `S`. O e-mail pessoal aparece só no campo de autor, como nos commits já publicados; o Pedro decidiu não reescrever.
- Branch `wip-panorama` apagada no GitHub: estava toda contida no `main` (`git branch -r --merged main`; nenhum commit fora). Não havia branch local.
- Commits novos deste repositório com o e-mail noreply do GitHub (`git config user.email`, só neste repositório).
- LinkedIn corrigido na seção Autor do README para `https://www.linkedin.com/in/pedro-christo-reis-9001b62b4/` (`5a29ceb`).
- Descrição e 10 tópicos do repositório colocados pelo Pedro na página do GitHub (o `gh` não está instalado nesta máquina).
- README do perfil (`pedrodalapacha/pedrodalapacha`): o projeto entrou como o primeiro de "Projetos em destaque", no formato dos outros (título com link, print da tela 1, pergunta, achado e três itens, ferramentas em código), com o e-mail noreply (`4aafba4`).

**Como verificar**
- Na página do repositório, o README mostra os 3 prints e o link do PDF abre (mesmo tamanho do arquivo local, 1.449.715 bytes).
- A API pública do GitHub devolve a descrição igual ao texto combinado e os 10 tópicos.
- `git status -sb` sem diferença em relação a `origin/main` nos dois repositórios.

**Pendência**
- Investigar por que a exportação nativa para PDF do Desktop encolhe a tela 5 (ver a entrada anterior).

## 14/12/2026 — Fator de escala da TIC Domicílios confirmado

**O que foi feito**
- O fator de escala da TIC Domicílios 2025 (indivíduos) foi confirmado pelo Cetic.br: `scale = 0.00653728727167566`, equivalente a 1,3009 × 1/199.
- "Provisório" retirado só da TIC Domicílios, em README, docs, `src/`, `sql/` e notebook 03. As entradas antigas deste diário ficam como estavam.
- A constante do código continua 1,3009: nenhum número publicado muda.

**Pendência**
- Fatores da TIC Empresas (1,1534 em 2024 e 1,1745 em 2025): continuam provisórios.
