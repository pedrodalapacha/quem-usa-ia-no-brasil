# Quem usa IA no Brasil: checagem das bases (10 de dezembro de 2026)

*O projeto se chamava "IA no mundo: onde o Brasil está" até a decisão de escopo v6. Repositório: `pedrodalapacha/quem-usa-ia-no-brasil`.*

## Decisão: escopo v7 — panorama em 3 capítulos (11/12/2026) — **vigente**
Substitui a v6 abaixo, que fica como histórico.

- **Título:** "A IA se espalha rápido, mas de forma desigual: onde o Brasil está?"
- **Capítulo 1, Mundo:** ranking e crescimento por país (Microsoft AI Diffusion, 4 períodos, Brasil destacado).
- **Capítulo 2, Brasil (pessoas):** a análise da TIC Domicílios 2025 já feita, **sem o enquadramento de RH**.
- **Capítulo 3, Brasil (empresas):** uso de IA por setor, porte e região, com o crescimento 2024–2025 (TIC Empresas). PINTEC só como nota de contexto.
- **Saem:** Europa. "Modelos mais usados" vai para "próximos passos" no README.
- **Condição:** nenhuma tela nova antes do go/no-go da TIC Empresas (abaixo).

## Go/no-go: TIC Empresas 2024 e 2025 (11/12/2026)

**Resultado: GO com três condições** (a 1 depende de decisão de Pedro).

| Checagem | Resultado |
|---|---|
| Microdados por empresa | ~~❌ Não existem.~~ **Corrigido em 11/12/2026 (ver "Revisão" abaixo):** existem, no arquivo `tic_empresas_{2024,2025}_pós_cec_base_de_microdados.zip`, com 6 mercados em vez de 8. O pacote chamado "microdados" é que traz só documentação e tabelas. |
| Tabelas por setor nas duas edições | ✅ Indicador H9 em proporção, margem de erro e total expandido: 3 portes, 5 regiões, 8 mercados de atuação, iguais em 2024 e 2025. |
| Mesma definição de uso de IA | ✅ Mesma pergunta H9, os mesmos 7 itens (A–G), o mesmo filtro e o mesmo universo. Só mudaram instruções ao entrevistador em 2025: repetir o enunciado a cada três itens e o guia de pronúncia de "machine learning". |
| Regra de grupos pequenos | ⚠️ **Margem ≤ ±7,5 pp: 16 de 16 recortes passam nas duas edições** (maior: Informação e comunicação 2025, ±6,6). **n ≥ 300: não verificável nas tabelas**, porque o Cetic não publica o n por setor, só a amostra total (4.453 em 2024; 4.174 em 2025). Na base por empresa, passa em todos os recortes (ver "Revisão"). |
| Fórmula de margem | ✅ Padrão do Cetic: margem = 1,96 × erro padrão, 95%, considerando o plano estratificado. Texto idêntico nos relatórios metodológicos das duas edições. O relatório não detalha o estimador de variância; usaremos as margens publicadas, sem recalcular. Não se aplica o fator 1,3009 (é da TIC Domicílios). |

**Fatos que mudam a leitura (vão para a nota do capítulo 3)**
- **Universo:** empresas com 10 ou mais pessoas ocupadas (≈ 506 mil em 2024; 535 mil em 2025).
- **Quem respondeu a H9:** só as empresas com área ou especialista de TI. As tabelas dividem pelo total de empresas, ou seja, quem não tem TI conta como "não usa". Isso provavelmente subestima o uso de IA (estimativa nossa, não do Cetic).
- **O Cetic avisa** que não é possível tirar conclusões de cruzamentos (porte × setor, por exemplo). Só recortes simples.

**H9 — empresas que usaram IA (%)** · margens publicadas; "variação" = diferença maior que √(m₂₀₂₄² + m₂₀₂₅²)

| Recorte | 2024 | 2025 | Diferença | Margem da diferença | Variação? | n efetivo implícito 2024 / 2025 |
|---|---|---|---|---|---|---|
| **Total** | 12,9 ±1,3 | 17,5 ±1,7 | +4,5 | 2,2 | **sim** | 2.396 / 1.871 |
| 10 a 49 pessoas | 10,3 ±1,4 | 14,9 ±1,8 | +4,6 | 2,3 | **sim** | 1.790 / 1.492 |
| 50 a 249 | 29,3 ±5,0 | 32,2 ±5,3 | +3,0 | 7,2 | não | 322 / 302 |
| 250 ou mais | 38,2 ±4,0 | 49,6 ±3,9 | +11,4 | 5,6 | **sim** | 554 / 642 |
| Norte | 12,9 ±3,6 | 21,9 ±5,0 | +9,1 | 6,2 | **sim** | 328 / 261 |
| Nordeste | 12,3 ±2,8 | 15,6 ±3,2 | +3,2 | 4,3 | não | 532 / 484 |
| Sudeste | 12,7 ±2,0 | 18,9 ±2,8 | +6,1 | 3,5 | **sim** | 1.041 / 730 |
| Sul | 13,1 ±2,9 | 15,6 ±3,2 | +2,4 | 4,4 | não | 508 / 485 |
| Centro-Oeste | 14,9 ±4,1 | 14,8 ±4,4 | 0,0 | 6,0 | não | 295 / 251 |
| Indústria de transformação | 12,2 ±2,5 | 14,2 ±2,9 | +2,1 | 3,8 | não | 661 / 550 |
| Construção | 9,1 ±2,6 | 14,3 ±3,6 | +5,2 | 4,4 | **sim** | 481 / 361 |
| Comércio e reparação de veículos | 10,3 ±2,4 | 16,6 ±3,5 | +6,3 | 4,2 | **sim** | 604 / 438 |
| Transporte, armazenagem e correio | 13,5 ±4,7 | 16,5 ±3,9 | +2,9 | 6,1 | não | 207 / 345 |
| Alojamento e alimentação | 8,7 ±3,3 | 9,8 ±4,0 | +1,1 | 5,2 | não | 281 / 212 |
| Informação e comunicação | 38,2 ±5,4 | 48,9 ±6,6 | +10,6 | 8,5 | **sim** | 309 / 223 |
| Imobiliárias, profissionais, científicas, administrativas | 20,0 ±4,5 | 24,3 ±4,5 | +4,3 | 6,4 | não | 308 / 346 |
| Artes, cultura, esporte e outros serviços | 14,1 ±4,1 | 18,7 ±5,4 | +4,6 | 6,8 | não | 272 / 199 |

- **Margem da diferença:** trata as duas edições como amostras independentes. O relatório não diz se há sobreposição de empresas entre os anos; se houver, a margem real da diferença é menor e o teste fica conservador.
- **n efetivo implícito** = p(1−p)·1,96²/m². É uma **estimativa nossa**, já descontado o efeito do plano amostral; não é o número de entrevistas. Ele fica abaixo de 300 em vários setores, mas não equivale ao n da regra.

**Condições do GO**
1. ~~**Decisão de Pedro — regra de grupos pequenos para tabelas publicadas:** proposta de valer só o critério de margem.~~ **Decidida em 11/12/2026** (margem ≤ ±7,5 pp **e** ≤ metade do valor; ver "Revisão" abaixo).
2. **Crescimento:** chamar de "cresceu" só o total e os 7 recortes com variação maior que a margem; nos outros, "dentro da margem de erro". Nunca ranquear setores pela variação.
3. **Texto obrigatório no capítulo 3:** universo (10+ pessoas ocupadas), H9 perguntada só a empresas com TI, sem cruzamentos.

**Arquivos de origem** (fora do repositório): `tic_empresas_{2024,2025}_microdados.zip` de cetic.br/pt/arquivos/empresas/, com as tabelas de proporção, de margem de erro e de total (aba H9), o questionário e os relatórios metodológico e de coleta.

### Revisão do go/no-go e decisões de Pedro (11/12/2026)

**Decisão de Pedro: regra de grupos pequenos para tabelas publicadas pelo Cetic**
- Um recorte só aparece sozinho se tiver **margem ≤ ±7,5 pp** e **margem ≤ metade do valor**.
- O **n efetivo implícito** fica só no notebook e no `src/emp_gonogo.py`, fora das telas.
- Onde houver microdados, vale também **n ≥ 300**.
- **Resultado:**
  - nas tabelas publicadas (8 mercados), os 17 recortes passam nas duas regras, em 2024 e em 2025;
  - na base por empresa (6 mercados), os 15 recortes passam também no n ≥ 300. O menor n é Informação e comunicação em 2025, com 343;
  - o recorte mais perto do limite de "metade do valor" é Alojamento e alimentação: margem de cerca de 0,4 vez o valor.

**Margem do crescimento: confirmada como √(m₂₀₂₄² + m₂₀₂₅²)**
- É a margem de p₂₀₂₅ − p₂₀₂₄ quando as amostras são independentes, porque as variâncias se somam. Não é a soma das margens, e não é a sobreposição de intervalos (que equivale à soma).
- Nada a refazer: a tabela acima já usava a raiz.
- **Sensibilidade:** com a soma das margens, Construção e Informação e comunicação deixariam de "crescer" nas tabelas publicadas; na base por empresa, Comércio também. A soma é conservadora demais para amostras independentes.
- Se houver empresas repetidas entre os anos (o relatório não informa), a margem real é menor, e o teste com a raiz já é conservador.

**Achado: existe base por empresa** — arquivo `tic_empresas_{2024,2025}_pós_cec_base_de_microdados.zip`, com esse nome exato no site do Cetic; o projeto não interpreta a sigla do nome
- Página de arquivos da TIC Empresas: `tic_empresas_{ano}_pós_cec_base_de_microdados.zip`, nas duas edições.
- **Conteúdo:**
  - CSV com 4.449 empresas (2024) e 4.171 (2025);
  - variáveis `H9_A`…`H9_G` e `H9_AGREG`, `PESO`, `rep1`–`rep200`;
  - porte, região e mercado **do cadastro**;
  - dicionário e tabelas próprias.
- **Diferença para as tabelas principais:** são **6 mercados**. Transporte, Imobiliárias/profissionais/administrativas e Artes/outros serviços estão juntos em "Serviços". O porte é o do cadastro, por isso "250 ou mais" dá 37,7% em vez de 38,2% em 2024.
- **Reprodução:**
  - as proporções da base batem com as tabelas que vêm no mesmo arquivo até 0,005 pp nos 15 recortes de cada ano;
  - as margens saem dos 200 pesos de réplica, com Σ(θᵣ − θ̄)²/199 e um **fator constante na variância: 1,1534 (2024) e 1,1745 (2025)**, reproduzindo as tabelas até 0,001 pp. É a mesma lógica do 1,3009 da TIC Domicílios (confirmado pelo Cetic.br em 14/12/2026), mas a origem destes dois fatores não é explicada.
- **Consequência:** o critério n ≥ 300 passa a ser verificável, e passa em todos os recortes da base por empresa.

| Recorte (base por empresa) | n 2024 | n 2025 |
|---|---|---|
| 10–49 / 50–249 / 250+ | 3.108 / 564 / 777 | 2.809 / 524 / 838 |
| Norte / Nordeste / Sudeste / Sul / Centro-Oeste | 452 / 679 / 1.865 / 872 / 581 | 374 / 645 / 1.809 / 853 / 490 |
| Indústria / Construção / Comércio / Alojamento / Inf. e comunicação / Serviços | 847 / 616 / 969 / 383 / 397 / 1.237 | 807 / 507 / 865 / 387 / 343 / 1.262 |

**Decisão de Pedro (11/12/2026): fonte do capítulo 3 = base por empresa (opção B)**
- A base por empresa (arquivo `tic_empresas_{ano}_pós_cec_base_de_microdados.zip`) é a **fonte principal de todas as telas e conclusões** do capítulo 3, com **6 mercados**: Indústria de transformação; Construção; Comércio e reparação de veículos; Alojamento e alimentação; Informação e comunicação; Serviços.
- **Os três mercados agrupados em "Serviços"** (Transporte, armazenagem e correio; Imobiliárias, profissionais, científicas e administrativas; Artes, cultura, esporte e outros serviços) aparecem só numa nota ou dica de ferramenta, com os números das tabelas publicadas e o rótulo **"dado publicado pelo Cetic, sem reprodução"**. Nenhuma conclusão se apoia neles.
- **Fatores de variância provisórios:** 1,1534 (2024) e 1,1745 (2025), sobre Σ(θᵣ − θ̄)²/199. Foram calibrados contra as margens das tabelas do mesmo arquivo, e a origem não é explicada pelo Cetic. Continuam provisórios; o 1,3009 da TIC Domicílios foi confirmado pelo Cetic.br em 14/12/2026. O notebook `notebooks/04_ia_nas_empresas.ipynb` mostra como eles afetam a margem do crescimento.
- **O nome do arquivo é citado como está.** O projeto não interpreta a sigla do nome.
- Opções que existiam, para registro: A (tabelas publicadas, 8 mercados, margens não reproduzíveis, sem n por setor); B (escolhida).

**Decisão de Pedro: a ressalva da H9 vai junto de cada número do capítulo 3, não só na nota**
- Todo número de uso de IA em empresas, em título, cartão, rótulo, dica ou texto, leva junto a base: "empresas com 10+ pessoas ocupadas; pergunta feita só a quem tem área ou especialista de TI".
- Forma curta, para rótulos: "% das empresas (10+ pessoas); pergunta só a empresas com TI".

**Código:** `src/coleta_tic.py --base empresas` baixa as tabelas, a base por empresa, o questionário e o relatório de 2024 e 2025, e confere o SHA-256 de cada arquivo. `src/emp_gonogo.py` refaz tudo desta seção a partir de `data/raw/` e grava `data/processed/tic_empresas_h9.csv`.

## Fechamento da Fase 1 (10/12/2026) — aprovada por Pedro
| Checagem | Resultado |
|---|---|
| Edição mais recente da TIC Domicílios | 2025 v1.1 (a 2026 ainda está em campo) ✅ |
| Download sem intervenção manual | Funciona do computador local ✅ |
| Rótulos das variáveis | Conferidos no dicionário v1.1 ✅ |
| Proporções publicadas (M1, M2, M3) | Reproduzidas até a 4ª casa ✅ (universo de cada tabela documentado) |
| Margens de erro publicadas | Reproduzidas com fator 1,3009 sobre `Σ(θᵣ − θ̄)² / (R − 1)` ✅ — fator confirmado pelo Cetic.br (14/12/2026) |
| Variável de trabalho (pergunta 5) | Ocupados (`PEA` 1–3) passa na regra; não há CBO ✅ |
| Documentos | `dicionario_de_dados.md`, `licencas.md`, `glossario.md`, `medidas.md` ✅ |

**Fórmula de variância usada em todo o projeto:** `var = 1,3009 × Σ(θᵣ − θ̄)² / (R − 1)`, R = 200, θ̄ = média das 200 réplicas. A fórmula da "versão original" mais abaixo (média de (réplica − estimativa)², dividindo por 200) foi só uma das variantes testadas; com ela, o fator equivalente seria ≈ 1,299.

## Decisão: escopo v6 — só TIC Domicílios 2025 (10/12/2026, Fase 1) — *substituída pela v7 (11/12/2026)*
Substitui a decisão "escopo enxuto" abaixo, que fica como histórico.

- **Novo título:** "Quem usa IA no Brasil, e o que falta para o resto usar".
- **Cliente fictício:** o RH de uma empresa média decidindo um programa de capacitação em IA.
- **Base única:** TIC Domicílios 2025, indivíduos v1.1 (já conferida contra a tabela M1).
- **Microsoft AI Diffusion:** só um número de contexto (Brasil 20,2%, 58º de 147 no 2º tri de 2026), sem regressão entre países, com a ressalva de que mede outra coisa (telemetria, pessoas de 15 a 64 anos).
- **Saem** (viram "próximos passos" no README): Análise A (regressão entre países com o Banco Mundial), capítulo de empresas (TIC Empresas × Eurostat) e as fontes apenas citadas (AI Index, OIT, "Canaries" etc.).
- **Power BI:** ~~3 telas~~ → 5 telas em formato de storytelling (decisão de 10/12/2026, abaixo).
- **Continuam valendo:** a regra para grupos pequenos e o fator 1,3009 na variância (confirmado pelo Cetic.br em 14/12/2026).

**As 5 perguntas**
| # | Pergunta | Variáveis | Condição antes de usar |
|---|---|---|---|
| 1 | Quantos usam e quem são | C13A × classe (A+B / C / DE), escolaridade, idade, sexo, área, região | Já reproduzido (M1) |
| 2 | O que pesa mais | Regressão logística ponderada; efeitos marginais em pontos percentuais | Explicar o método antes do código |
| 3 | Para que usam | C13B | Reproduzir o denominador da tabela M2 |
| 4 | Por que os outros não usam | C13C, separando barreiras que um treinamento resolve (falta de habilidade, não conhecer a ferramenta) das que não resolve | Reproduzir o denominador da tabela M3 |
| 5 | O mesmo retrato entre ocupados | Variável de ocupação/condição de atividade | Confirmar a variável e se o grupo passa na regra |

**Resultado da sessão 2 (10/12/2026)**
- **Pergunta 3 (M2) e 4 (M3): ✅ denominadores reproduzidos** até a 4ª casa. O Cetic usa `C13A == 1` (M2) e `C13A == 0` (M3) sem filtrar `C3`, apesar do título "usuários de internet". Na análise própria usaremos `C3 == 1` em tudo, por coerência com a M1 (diferença < 1 ponto). Detalhes em `docs/dicionario_de_dados.md`.
- **Fator 1,3009: confirmado em M1, M2 e M3** (razão de variâncias 1,3008–1,3009 em todos os testes). Confirmado pelo Cetic.br em 14/12/2026: `scale = 0.00653728727167566`, equivalente a 1,3009 × 1/199.
- **Pergunta 5: ✅ viável, com ajuste de nome.** Não existe variável de *ocupação* (CBO/ISCO); existe condição de atividade (`PEA`), posição na ocupação (`OCUP_12`) e formalidade (`TIPO_OCUP`). Ocupados = `PEA` 1–3. Entre usuários de internet:

| Recorte | n | Uso de IA | Regra |
|---|---|---|---|
| Força de trabalho (confere com M1: 38,8659 ± 2,9037) | 11.683 | 38,9% ± 2,9 | ✅ |
| Ocupados (`PEA` 1–3) | 10.723 | 39,0% ± 3,1 | ✅ |
| Ocupados formais | 5.588 | 42,8% ± 3,8 | ✅ |
| Ocupados informais | 5.135 | 33,3% ± 4,6 | ✅ |
| Empregados do setor privado (`OCUP_12 = 3`) | 3.577 | 44,2% ± 4,9 | ✅ |

Cruzamentos dentro dos ocupados (ex.: ocupados × classe) passam pela regra caso a caso na análise.

## Decisão: especificação do modelo da pergunta 2 (10/12/2026, aprovada por Pedro antes de rodar)
Fixada antes de qualquer resultado do modelo. Só foram vistas contagens de entrevistados por categoria (não resultados de uso de IA).

**Modelo principal:** regressão logística ponderada por `PESO`. Universo: usuários de internet (`C3 = 1`), n = 18.045. Resposta: `usa_ia` (97/98 = não, como nas proporções).

| Variável | Categorias | Referência | Efeitos reportados |
|---|---|---|---|
| Classe | A+B, C, DE | C | A+B; DE |
| Escolaridade | Até fundamental (Analfabeto/Ed. Infantil + Fundamental), Médio, Superior | Médio | Até fundamental; Superior |
| Faixa etária | 10–15, 16–24, 25–34, 35–44, 45–59, 60+ | 25–34 | 10–15; 16–24; 35–44; 45–59; 60+ |
| Sexo | Masculino, Feminino | Masculino | Feminino |
| Área | Urbana, Rural | Urbana | Rural |
| Região | Sudeste, Nordeste, Sul, Norte, Centro-Oeste | Sudeste | Nordeste; Sul; Norte; Centro-Oeste |
| Cor ou raça | Branca, Preta, Parda, Outras ou não respondeu (Amarela + Indígena + Não respondeu) | Branca | Preta; Parda (**"Outras" é só controle, não reportado**: grupos que não passam na regra) |
| Ocupado | Sim (`PEA` 1–3), Não | Não | Sim |

- **Efeitos marginais reportados no modelo principal: 18** (2 + 2 + 5 + 1 + 1 + 4 + 2 + 1). **Correção de Holm aplicada aos 18 testes** (α = 5%). Fora do modelo: renda familiar (quase redundante com a classe).
- **Efeito marginal médio (AME):** para cada pessoa, probabilidade prevista com a categoria × com a referência, mantendo o resto; média ponderada da diferença, em pontos percentuais.
- **Incerteza:** o modelo é reajustado com cada um dos 200 pesos de réplica; var = 1,3009 × Σ(AMEᵣ − média)² / 199; IC 95% = AME ± 1,96 × √var. Premissa: o fator 1,3009 foi calibrado em proporções, não em coeficientes.
- **Sensibilidade (pedido de Pedro):** todas as margens e o Holm são recalculados **sem o fator 1,3009**; o notebook diz explicitamente se alguma conclusão (efeito significativo após Holm ou não) muda.

**Modelos de robustez** (Holm aplicado dentro de cada modelo, ao número de efeitos dele; as conclusões principais vêm do modelo principal):
1. **Só ocupados** (pergunta 5), n = 10.723, sem a variável "ocupado". A faixa 10–15 tem só 175 ocupados (< 300) → **junta com 16–24** ("10 a 24 anos") neste modelo. Efeitos: 2 + 2 + 4 + 1 + 1 + 4 + 2 = 16.
2. **Sem a variável "ocupado"** (mesmo universo do principal): 17 efeitos.

**"Ocupado" pode ser mediador:** parte do efeito da escolaridade pode passar pelo trabalho (quem estudou mais trabalha mais, e em funções que usam IA). A diferença entre o AME da escolaridade **sem** e **com** "ocupado" no modelo mede quanto do efeito da escolaridade é absorvido pela ocupação. É uma decomposição descritiva, não uma estimativa causal de mediação.

## Decisão: painel em 5 telas, como storytelling (10/12/2026)
Substitui as 3 telas do escopo v6.

| # | Tela | Conteúdo |
|---|---|---|
| 1 | Introdução: por que isso importa | Quase só texto. Um número de contexto da Microsoft (Brasil 20,2%, 58º de 147), com a ressalva de que é telemetria e não se compara com a TIC. A pergunta do RH e o que o painel responde. |
| 2 | Quem usa | Proporções da P1; segmentador Todos / Ocupados / Formais / Informais. |
| 3 | O que pesa mais | Efeitos marginais do **modelo de 16+** (base das recomendações). |
| 4 | O que falta para quem não usa | A tela de barreiras aprovada (número grande "só treináveis", barras cinza com destaque laranja, contraste 66% × só treináveis); mesmo segmentador. |
| 5 | Conclusão | Quase só texto: 3 recomendações ao RH, cada uma ligada a um número das telas anteriores. |

- O rodapé de cada tela faz a pergunta que leva à próxima.
- Nenhuma tela com dados de outras pesquisas; no máximo uma nota com fonte na tela 5.
- **Tela 4 aprovada (10/12/2026).** Título-conclusão em duas linhas, com "1 em cada N" dinâmico pelo segmentador. Um gráfico só, com as 4 categorias; a residual se chama "Só privacidade ou outro motivo". Dica de ferramenta por barra, com valor, margem e definição. Fatos de apoio só com 66,3% e 63,3%, já que 47,7% e 28,6% estão nas barras. Prévia: `docs/img/previa_tela4.png`; o "antes" é `previa_tela4_v1.png`.
- **Tela 5, recomendação 1, checada antes de fechar (10/12/2026, descritivo e pós-hoc).** Pedro pediu: se os mais velhos ou menos escolarizados citassem mais "só falta de interesse", a recomendação viraria "comece por eles, mostrando usos antes de ensinar". Resultado: **é o contrário.**
  - 60+: só falta de interesse 14,0 ±2,9 e só treináveis 32,3 ±5,2. Na faixa de 25–34: 41,3 ±7,2 e 11,2 ±3,0.
  - Fundamental: 17,2 ±2,3 e 27,0 ±3,3. Médio: 33,9 ±4,1 e 13,6 ±2,5.
  - As duas comparações são conclusivas, sem sobreposição dos intervalos. Superior e 16–24 falham na regra em parte dos indicadores.
  - **A recomendação 1 fica "comece por quem tem menos escolaridade e mais idade"**, com o apoio de que, entre eles, as barreiras citadas são mais treináveis.
  - A recomendação 3 ("mostrar usos") se aplica mais aos mais jovens e mais escolarizados.

- **Tela 5:** uma das 3 recomendações fica ligada aos 28,6% que citaram só falta de interesse: "o caminho é mostrar usos, não ensinar". É **opinião/hipótese**, não testada pelos dados, e o texto diz isso.

## Decisão: paleta "Ipê" para as prévias e o tema do Power BI (10/12/2026)
Uma única cor de destaque, a mesma nas 5 telas.

| Papel | Nome | Cor | Contraste sobre o fundo |
|---|---|---|---|
| Fundo | Nuvem | `#F6F5FB` | — |
| Destaque (barra da conclusão, número grande, 2ª linha do título, "Conclusão →") | Ipê-roxo | `#6C4CF0` | 4,9:1 (passa AA como texto) |
| Barras do resto | Neblina | `#A8A3BE` | 2,2:1, por isso **sempre com rótulo direto** |
| Texto do título | Tinta | `#1E1E2E` | 15,1:1 |
| Texto de apoio | Cinza-arroxeado | `#5F5A78` | 6,0:1 |
| Filetes | Lavanda | `#E4E2EE` | só separador |

**Validador de daltonismo** (destaque + Neblina sobre Nuvem):
- separação para daltonismo passa (ΔE 23,8, protanopia), e visão normal também (ΔE 26,3);
- contraste da Neblina: aviso, atendido com rótulo direto;
- croma da Neblina: reprovado (0,039, "parece cinza"). O teste é para paletas categóricas. Aqui a Neblina é o neutro intencional de um esquema "cinza + um destaque", então a reprovação não se aplica a esse papel.
- Se algum dia houver mais de uma série com identidade própria, a paleta precisa ser revalidada.

## Análise adicional PÓS-HOC: modelo principal só com 16 anos ou mais (10/12/2026)
**Pós-hoc:** decidida por Pedro **depois** de ver os resultados do modelo registrado.

**Motivo:** no modelo registrado, o efeito de 10–15 anos é +25,9 pontos, enquanto a diferença bruta é −4,6. Quase todos de 10 a 15 anos estão no fundamental por causa da idade. O modelo os compara com adultos de 25–34 anos que também têm só o fundamental, uma comparação que quase não existe na população. A faixa pode distorcer os demais efeitos, em especial o de "até fundamental".

**Especificação:** igual ao modelo principal (mesmas variáveis, referências e junções), no universo de usuários de internet com 16 anos ou mais. Efeitos reportados: os 18 do principal menos "10 a 15 vs 25 a 34" = **17**, com Holm sobre 17.

**Critério de "mudança relevante", fixado antes de rodar.** A comparação é feita nos 17 efeitos comuns, e há mudança relevante se:
- algum efeito mudar de conclusão (significativo ↔ não significativo, após Holm); **ou**
- algum efeito variar 3 pontos percentuais ou mais entre os dois modelos.

**Consequência:** se houver mudança relevante, as recomendações ao RH passam a usar o modelo de 16+, e o texto diz isso. O público do RH é adulto. O modelo registrado continua reportado como o principal da pré-especificação.

**Resultado (10/12/2026, depois de rodar; n = 16.891):** **mudança relevante, sim.**
- Três efeitos deixam de ser significativos após Holm: A+B vs C (+7,8 ±7,1), Rural vs Urbana (−5,8 ±4,4) e Ocupado (+5,7 ±4,1).
- Nenhum efeito variou 3 pontos ou mais; a maior variação foi de 1,9 ponto.
- Continuam significativos: escolaridade (superior +28,0 ±5,0; até fundamental −10,4 ±3,9), todas as faixas de idade e DE vs C (−8,9 ±4,2).
- Rural e ocupado seriam significativos sem o fator 1,3009.
- **As recomendações ao RH usam o modelo de 16+**, e o notebook diz isso.
## Decisão: classificação das barreiras de não uso — pergunta 4 (10/12/2026, antes de calcular os números)
Decidida por Pedro antes de qualquer número de barreira ser calculado, para que a classificação não seja escolhida pelo resultado.
Universo: usuários de internet que responderam "não" à C13A (`C3 = 1` e `C13A = 0`). Motivos são de múltipla escolha.

| Motivo (C13C) | Classe | Justificativa |
|---|---|---|
| B — não conhece a ferramenta | **Treinável** | Apresentar a ferramenta resolve |
| C — falta de habilidade | **Treinável** | É o que um treinamento ensina |
| D — preocupação com segurança ou privacidade | **Parcial — reportada à parte** | Orientação de uso seguro e política da empresa reduzem, mas parte é escolha legítima. Não entra em nenhum indicador de "treinável" |
| A — falta de interesse ou necessidade | **Não treinável** | Treinamento não cria necessidade |
| Outro (0,6%) | Fora da classificação | Pequeno e indefinido |

**Indicadores**
1. **Tem pelo menos uma barreira treinável:** B **ou** C. (D não conta.)
2. **Privacidade (D):** reportada sozinha, como proporção própria.
3. **Divisão sem sobreposição de quem não usa** (cada pessoa em exatamente uma categoria; somam 100%), com base só em A, B e C:
   - **Só barreiras treináveis:** B ou C, e não A.
   - **Mistas:** B ou C, e também A.
   - **Só falta de interesse:** A, e nem B nem C.
   - **Nenhuma de A, B ou C** (só privacidade, só "outro" ou nenhum motivo): categoria residual, necessária para a divisão somar 100%. D não muda a categoria de ninguém.

**Nota obrigatória junto aos números:** mostrar usos práticos da IA pode alcançar parte do grupo "só falta de interesse" (quem não vê necessidade talvez não conheça os usos). Isso é uma hipótese, **não** é contado como resultado nem somado aos treináveis.

**Acréscimos de Pedro (10/12/2026, início da Fase 6)**
- **Linguagem:** a C13C é uma lista de itens de sim ou não. Em todo texto, tela e relatório, escrever "X% **citaram** falta de habilidade", nunca "o motivo é".
- **Limitação a registrar no relatório:** a base não identifica o motivo *principal* de cada pessoa, e respostas em lista de sim/não podem ter tendência a "sim" em vários itens (aquiescência), o que infla a categoria "mistas".
- **Divisão das barreiras também entre ocupados, formais e informais** (o número mais relevante para o RH). Todos passam na regra:

| Recorte (não usam IA) | n | Só treináveis | Mistas | Só falta de interesse | Nenhuma de A/B/C |
|---|---|---|---|---|---|
| Todos | 13.279 | 18,6 ± 1,9 | 47,7 ± 3,0 | 28,6 ± 2,7 | 5,1 ± 1,1 |
| Ocupados | 7.407 | 16,3 ± 2,6 | 49,5 ± 3,9 | 29,8 ± 3,5 | 4,4 ± 1,7 |
| Ocupados formais | 3.559 | 12,6 ± 3,3 | 48,8 ± 5,9 | 34,3 ± 5,2 | 4,3 ± 2,3 |
| Ocupados informais | 3.848 | 21,0 ± 3,7 | 50,3 ± 4,6 | 24,2 ± 3,7 | 4,5 ± 2,5 |

Formais × informais: os intervalos não se sobrepõem em "só treináveis" (9,3–15,9 × 17,3–24,7) nem em "só falta de interesse" (29,1–39,5 × 20,5–27,9) → diferença conclusiva pelo critério do projeto. Nas "mistas" a diferença não é conclusiva. São comparações feitas depois de ver os dados: tratar como descritivas, não como hipótese testada. Mart: `data/marts/barreiras_por_grupo.parquet` (recortes OCUPAÇÃO e TIPO DE OCUPAÇÃO).

## Decisão: escopo enxuto (10/12/2026, antes da Fase 1) — *substituída pela v6*
Com 6 a 10 horas por semana, um projeto de 12 a 13 semanas corre o risco de parar no meio. Um projeto enxuto e terminado vale mais que um ambicioso pela metade. Os cortes tiram volume, não rigor: as duas análises próprias que ficam (A e B) já mostram junção de bases, regressão, pesos amostrais e a regra para grupos pequenos.

| Corte | Antes | Depois | Motivo |
|---|---|---|---|
| **Análise C** (OIT × PNAD) | Análise própria com microdados da PNAD | Capítulo 5 vira **contexto citado** (OIT 2025; Brynjolfsson et al., "Canaries"). Recomendação ao cliente: mapear as ocupações da própria empresa com o índice da OIT | Maior risco (escores baixáveis? cobertura ≥ 90%?), maior custo (~2,5–3 semanas), ensina pouco além de A e B, e uma parcela nacional não diz quanto da força de trabalho *da empresa* está exposta |
| **Capítulo 1** (Epoch AI) | Base processada + tela de contexto | **Contexto citado** (Stanford AI Index 2026: investimento e ritmo dos modelos) | Não sustenta conclusão própria; quase 1 semana de trabalho para algo que uma frase com fonte resolve |
| **Fase 5** (Excel) | Fase separada | **Entra na Fase 4**: conferência dos números contra as publicações, mantendo `excel/conferencia.xlsx` como saída | Uma fase só para isso é burocracia; o arquivo fica porque mostra Excel no portfólio a custo baixo |

**Saem do projeto:** PNAD Contínua, `docs/correspondencia_ocupacoes.md`, `notebooks/05_trabalho_exposto.ipynb`, coleta da Epoch, go/no-go 4 e 5.
**Telas do Power BI:** 4 (O Brasil no mundo, Quem usa no Brasil, Empresas, O que fazer). Contexto e Trabalho ficam no relatório, em texto com fonte.
**O RS continua:** passa na regra para grupos pequenos na TIC Domicílios (n = 793, ±7,1) e pode aparecer na Análise B.
**Ordem de entrega:** depois da Fase 1, fazer a Análise B (capítulo 3) de ponta a ponta e publicar primeiro no GitHub; em seguida A, Empresas, Power BI e relatório.
**Estimativa:** 7 a 8 semanas a 8 h/semana.

## Decisão: regra para grupos pequenos (vale para todo o projeto)
Decidida antes da análise, para não escolher recortes depois de ver os resultados.

- **Um grupo só aparece sozinho** (em gráfico, tabela, título ou texto) se cumprir as duas condições:
  1. ter **pelo menos 300 entrevistados**;
  2. ter **margem de erro de no máximo ±7,5 pontos percentuais** (intervalo de 95%).
- **Se não cumprir:**
  1. Juntar com a categoria vizinha que faça sentido (ex.: classes A e B juntas). A junção é decidida pelo significado do grupo, não pelo resultado.
  2. Se não houver junção que faça sentido, não mostrar o número. Escrever "amostra insuficiente" na tabela completa do apêndice.
- **Nunca** usar um grupo que não passou na regra em título, número de destaque ou recomendação.
- **Grupos que passam, mas com margem acima de ±5 pontos:** podem aparecer, sempre com o intervalo visível. Não comparar com outro grupo se os intervalos se sobrepõem; nesse caso, escrever "diferença não conclusiva".
- **Onde se aplica:** TIC Domicílios (Análise B), TIC Empresas e qualquer cruzamento de pesquisa amostral. (A PNAD saiu do escopo com a Análise C.)
- **Onde não se aplica:** a Microsoft (estimativa por telemetria, sem amostra) e o Eurostat (estatística oficial publicada). Mesmo assim, mostrar a limitação de cada fonte.
- Os números que não passarem ficam registrados no notebook com o motivo, para transparência.

### Como a regra muda o que já foi calculado
| Recorte | n | Margem | Decisão |
|---|---|---|---|
*Revisado em 10/12/2026 (Fase 1, sessão 1): denominador corrigido para `C3 == 1` e margens no padrão publicado pelo Cetic (ver `docs/dicionario_de_dados.md`).*

| Recorte | n | Margem | Decisão |
|---|---|---|---|
| Classe A | 117 | ±17,8 (publicada) | ❌ não aparece sozinha → usar **classes A e B juntas** |
| Classes A+B | 1.821 | ±6,5 | ✅ |
| Classe B | 1.704 | ±6,9 (publicada) | ✅ só dentro de "A e B" (para manter a escala A+B, C, DE) |
| Classe C | 8.652 | ±2,8 (publicada) | ✅ |
| Classes DE | 7.572 | ±2,3 (publicada) | ✅ |
| Rio Grande do Sul | 746 | ±8,2 | ❌ **não passa** (margem > 7,5) → junção pelo significado: **Região Sul** (n = 2.261, ±5,2 publicada). RS sozinho só no apêndice, como "amostra insuficiente" |
| `GRAU_INSTRUCAO_1` (detalhado) | vários grupos com n < 300 | — | ❌ usar `GRAU_INST_1` (4 níveis) |

Nota: com a fórmula padrão sem o fator de escala, o RS teria ±7,2 e passaria. A decisão segue a fórmula que reproduz as margens publicadas, não a que favorece o recorte.

**Grupos de cor ou raça (Fase 3, 10/12/2026):** amarela (n = 445, ±13,0), indígena (n = 301, ±14,1) e "não respondeu" (±14,6) não passam na regra e não têm junção que faça sentido → só no apêndice, como "amostra insuficiente".
**Requisito do relatório final (pedido por Pedro):** incluir uma frase explicando que indígenas e amarelos foram para o apêndice porque a margem de erro passa de ±7,5 pontos, e não por falta de interesse no grupo.

**Requisito do notebook e do relatório (Pedro, 10/12/2026):** em cor ou raça, mostrar a diferença bruta (cerca de 7 pontos) **e** a ajustada. Explicar que a diferença acompanha classe, escolaridade e área, que também são desigualdades raciais. Nunca escrever que cor ou raça "não influencia".

O número de 69% da classe A continua válido como dado publicado pelo Cetic e pode ser citado como fonte, mas não entra nas conclusões do projeto.

## Microsoft AI Diffusion
- Repositório: github.com/microsoft/ai-diffusion-report, arquivo `data/AI_Diffusion_Q22026_Update.csv`. Licença MIT.
- 147 economias e 4 períodos: 1º semestre de 2025, 2º semestre de 2025, 1º trimestre de 2026 e 2º trimestre de 2026.
- O arquivo não está todo em UTF-8. Em Python, ler com `encoding="latin-1"` e conferir os nomes com acento.
- Brasil: 15,6%, 17,1%, 19,1% e 20,2% nos quatro períodos. No 2º trimestre de 2026, ficou em 58º de 147.

## TIC Domicílios 2025, base de indivíduos v1.1
- Arquivo: `https://cetic.br/media/microdados/1131/tic_domicilios_2025_individuos_base_de_microdados_v1.1.csv`. Tem 45,8 MB, separador `;`, 24.535 registros e 475 colunas. Licença CC BY 4.0.
- O download pelo ambiente do Claude é bloqueado. O arquivo foi lido pelo Chrome.
- **Variáveis de IA:**
  - `C13A`: uso de IA nos últimos 3 meses.
  - `C13B_A` a `C13B_C` e `C13B_OUTRO`: finalidade de uso.
  - `C13C_A` a `C13C_D` e `C13C_OUTRO`: motivo de não uso.
- **Códigos da C13A no CSV:** 1 = sim, 0 = não, 97 e 98 = não sabe ou não respondeu, 99 = não se aplica. O questionário usa 2 para "não"; o CSV usa 0.
- **Pesos:** `PESO` (peso principal) e `rep1` a `rep200` (pesos replicados).
- **Variáveis para a Análise B:**
  - `CLASSE_2015` (1 = A, 2 = B, 3 = C, 4 = DE)
  - `GRAU_INST_1` (4 níveis) e `GRAU_INSTRUCAO_1` (detalhado)
  - `FAIXA_ETARIA`, `SEXO`, `AREA`, `COD_REGIAO_2`, `COD_UF`
  - `RENDA_FAMILIAR`, `PEA`, `RACA`, `IDADE`
  - Confirmar os rótulos no dicionário v1.1.

## Reprodução dos números publicados

### Revisão de 10/12/2026 (Fase 1, sessão 1) — substitui a tabela abaixo
- **Base correta:** usuários de internet, `C3 == 1` (n = 18.045). Com ela, as proporções batem com a tabela M1 publicada em todos os 23 grupos (diferença < 0,01 ponto): total **32,50%** (publicado 32,499%), classes DE 16,33%, superior 59,02%.
- **Margens:** a fórmula padrão de bootstrap dá margens ~12% menores; um fator constante de 1,3009 na variância reproduz a M1 até a 4ª casa (total ±2,07). Detalhes e pendências em `docs/dicionario_de_dados.md`.
- **Rótulos:** confirmados no dicionário v1.1 (`CLASSE_2015`, `GRAU_INST_1`, `FAIXA_ETARIA`, `AREA`, `COD_REGIAO_2`). `GRAU_INST_1 = 1` = "Analfabeto/Educação Infantil"; 0,04% é real.

### Versão original (denominador errado; mantida para registro)
Base: quem respondeu à C13A (códigos 0, 1, 97 e 98). Ponderado por `PESO`. Os intervalos de 95% usam os 200 pesos replicados, com variância = média dos (réplica − estimativa)². A fórmula precisa ser confirmada contra as margens de erro que o Cetic publica.

| Recorte | Calculado | Publicado |
|---|---|---|
| Total | 31,8% [30,0–33,5], n = 19.175 | 32% |
| Classe A | 69,3% [53,8–84,8], n = 119 (não passa na regra) | 69% |
| Classe B | 51,3% [45,3–57,4] | — |
| Classe C | 31,3% [28,9–33,6] | — |
| Classes DE | 15,8% [13,9–17,7] | 16% |
| GRAU_INST_1 = 4 (superior?) | 58,7% [54,3–63,1] | 59% (superior) |
| GRAU_INST_1 = 2 (fundamental?) | 16,0% [14,0–18,0] | 17% (fundamental) |
| Área 1 / 2 | 33,5% / 17,8% | — |
| RS (COD_UF 43) | 38,2% [31,1–45,2], n = 793 | — |

**Faixa etária (códigos 1 a 6):** 39,2%, 55,0%, 43,6%, 29,6%, 17,3% e 6,0%. Provavelmente correspondem a 10–15, 16–24, 25–34, 35–44, 45–59 e 60 ou mais; conferir no dicionário.

**Pendências** (atualizadas em 10/12/2026):
- ~~Calcular "classes A e B juntas" com intervalo.~~ Feito: 53,3% ± 6,5.
- ~~Conferir o rótulo de `GRAU_INST_1 = 1`.~~ Feito.
- ~~Conferir rótulos de `COD_REGIAO_2` e `AREA`.~~ Feito.
- ~~Confirmar com o Cetic o fator 1,3009 na variância.~~ Confirmado pelo Cetic.br em 14/12/2026.
- ~~Reproduzir o denominador da tabela M2.~~ Feito (e M3 também).
