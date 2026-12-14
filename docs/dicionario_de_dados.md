# Dicionário de dados

## TIC Domicílios 2025 — base de indivíduos v1.1 (Cetic.br)

**Dados de:** 10/12/2026 (download). **Licença:** CC BY 4.0.
**Arquivos** (em `data/raw/tic_domicilios_2025/`, fora do Git):
| Arquivo | Origem |
|---|---|
| `tic_domicilios_2025_individuos_v1.1.csv` (45.841.951 bytes) | cetic.br/media/microdados/1131/tic_domicilios_2025_individuos_base_de_microdados_v1.1.csv |
| `dicionario_v1.1.xlsx` | cetic.br/media/microdados/1130/tic_domicilios_2025_individuos_dicionario_de_variaveis_v1.1.xlsx |
| `tabelas/` (proporção, margem de erro, total) | cetic.br/media/microdados/986/tic_domicilios_2025_individuos_tabelas_xlsx_v1.0.zip |
| `relatorio_metodologico_v1.0.pdf` | cetic.br/media/microdados/1026/tic_domicilios_2025_relatorio_metodologico_v1.0.pdf |

Edição mais recente: a TIC Domicílios 2026 ainda está em campo (dez/2026); não há microdados 2026.

### Formato do CSV
- Separador `;`, **vírgula decimal** (ler com `decimal=","`; sem isso, `PESO` e as réplicas viram texto).
- 24.535 linhas × 475 colunas. Uma linha = um entrevistado de 10 anos ou mais.

### Variáveis usadas (rótulos conferidos no dicionário v1.1)
| Variável | Descrição | Códigos |
|---|---|---|
| `C3` | Quando usou a internet pela última vez | 1 = há menos de 3 meses **(usuário)**; 2 = entre 3 e 12 meses; 3 = mais de 12 meses; 99 = não se aplica |
| `C13A` | Usou ferramenta de IA (ChatGPT, Copilot, Gemini, Meta IA) nos últimos 3 meses | 1 = sim; **0 = não** (no questionário é 2); 97 = não sabe; 98 = não respondeu; 99 = não se aplica |
| `C13B_A`, `_B`, `_C`, `_OUTRO` | Finalidade: profissional; escolar/faculdade; pessoal; outra | mesmos códigos da C13A |
| `C13C_A`, `_B`, `_C`, `_D`, `_OUTRO` | Motivo de não uso: falta de interesse; não conhece; falta de habilidade; segurança/privacidade; outro | mesmos códigos |
| `CLASSE_2015` | Classe (Critério Brasil 2015) | 1 = A; 2 = B; 3 = C; 4 = DE |
| `GRAU_INST_1` | Grau de instrução (4 níveis) | 1 = Analfabeto/Educação Infantil; 2 = Fundamental; 3 = Médio; 4 = Superior |
| `FAIXA_ETARIA` | Faixa etária | 1 = 10–15; 2 = 16–24; 3 = 25–34; 4 = 35–44; 5 = 45–59; 6 = 60+ |
| `SEXO` | Sexo | 1 = masculino; 2 = feminino |
| `AREA` | Área | 1 = urbana; 2 = rural |
| `COD_REGIAO_2` | Região | 1 = Sudeste; 2 = Nordeste; 3 = Sul; 4 = Norte; 5 = Centro-Oeste |
| `COD_UF` | UF (código IBGE) | 43 = RS; demais pelo padrão IBGE |
| `PESO` | Peso amostral (calibrado à PNAD Contínua) | soma = 185,4 milhões de pessoas |
| `rep1`–`rep200` | Pesos de réplica bootstrap | **não constam no dicionário**; existem no CSV |
| `PEA` | Condição de atividade | 1 = trabalha, remunerado; 2 = trabalha, não remunerado (ajudante); 3 = trabalha, afastado; 4 = procurou trabalho (30 dias); 5 = fora da força de trabalho |
| `PEA_2` | Agrupamento de `PEA` | 1 = na força de trabalho (`PEA` 1–4); 2 = fora (`PEA` 5) |
| `TIPO_OCUP` | Tipo de ocupação (agrupamento) | 1 = formal; 2 = informal; dicionário diz 4 = não se aplica, mas **o CSV usa 99** |
| `OCUP_12` | Posição na ocupação | 1 = doméstico; 2 = militar; 3 = empregado setor privado; 4 = empregado setor público; 5 = empregador; 6 = conta própria; 7 = familiar não remunerado; 97/98/99 |

**Não há variável de ocupação (CBO/ISCO)** — só posição na ocupação (`OCUP_12`) e formalidade (`TIPO_OCUP`). A pergunta 5 trata de *ocupados*, não de *ocupações*.

### Armadilhas encontradas
1. **Denominador da C13A.** A C13A foi respondida também por 1.130 não usuários (`C3` = 2, 3 ou 99). O universo oficial ("usuários de internet") é **`C3 == 1`** (n = 18.045). O filtro `C13A != 99` (n = 19.175) dá 31,8% em vez dos 32,5% publicados.
2. **Vírgula decimal** no CSV (ver acima).
3. **`GRAU_INST_1 = 1`** dá 0,04% (2 "sim" em 472 usuários): é real, não erro de código. O grupo é quase todo de 60 anos ou mais. Publicado: 0,0418%.

### Pesos replicados: como o Cetic calcula a margem de erro
Fonte: relatório metodológico, p. 54–55. Método de replicação bootstrap (`as.svrepdesign`, pacote `survey` do R), 200 réplicas, margem = 1,96 × erro padrão.

**Conferência contra a tabela M1** (C13A, usuários de internet):
- **Proporções: reproduzidas com exatidão** (diferença < 0,01 ponto em todos os 23 grupos publicados).
- **Margens:** a fórmula padrão `var = Σ(θᵣ − θ̄)² / (R − 1)` dá margens ~12% menores que as publicadas. A razão de variâncias publicada/calculada é **1,3009, constante** em todos os grupos da M1 (total, área, região, sexo, instrução, idade, classe).
- ~~Na M2 a razão é ~1,25.~~ Era efeito do universo errado. Com o universo correto (ver abaixo), a razão é **1,3009 também na M2 e na M3**, e a margem da força de trabalho na M1 (38,87% ± 2,90) bate com a publicada.

### Universos de cada tabela publicada (reproduzidos até a 4ª casa)
| Tabela | Título | Universo que reproduz | n |
|---|---|---|---|
| M1 | Usuários de internet, por uso de IA | `C3 == 1` | 18.045 |
| M2 | Usuários que usaram IA, por finalidade (C13B) | **`C13A == 1`, sem filtrar `C3`** | 4.561 |
| M3 | Usuários que não usaram IA, por motivo (C13C) | **`C13A == 0`, sem filtrar `C3`** | 14.224 |

Inconsistência do Cetic: M2 e M3 dizem "usuários de internet" no título, mas incluem 133 (M2) e 945 (M3) entrevistados com `C3 ≠ 1`. Em todas, 97/98 ficam no denominador.
**Decisão:** reproduzir as tabelas publicadas com o universo delas (para conferência) e, na análise própria, usar `C3 == 1` em todas as perguntas, por coerência com a M1. Diferença esperada: < 1 ponto.

**Decisão:** usar `var = 1,3009 × Σ(θᵣ − θ̄)² / (R − 1)`, que reproduz a M1 até a 4ª casa. É a opção conservadora (intervalos mais largos). Status: **confirmado pelo Cetic.br** (14/12/2026) para a TIC Domicílios 2025, indivíduos: `scale = 0.00653728727167566`, equivalente a 1,3009 × 1/199. O projeto usa o valor com 4 casas (1,3009).

## Marts do panorama (`src/marts_panorama.py`)

### `data/marts/empresas_uso_ia.parquet` — indicador H9 da TIC Empresas, 2024 e 2025 (18 linhas)
| Coluna | Tipo | O que é |
|---|---|---|
| `fonte` | texto | `base_por_empresa` (nossa estimativa) ou `tabelas_publicadas` (os 3 setores agrupados em "Serviços", só como dado publicado) |
| `fonte_rotulo` | texto | a mesma fonte, por extenso |
| `recorte_tipo` | texto | `Total`, `Setor`, `Porte` ou `Região` |
| `recorte` | texto | rótulo original do Cetic (ex.: "De 250 pessoas ocupadas ou mais") |
| `rotulo` | texto | rótulo exibido no painel (ver tabela abaixo) |
| `p_2024`, `p_2025` | número | % das empresas que usaram IA |
| `m_2024`, `m_2025` | número | margem de erro de 95%, em pontos |
| `n_2024`, `n_2025` | número | empresas na amostra |
| `dif`, `m_dif` | número | variação de 2024 a 2025 e a margem dela, √(m₂₀₂₄² + m₂₀₂₅²) |
| `cresceu`, `no_limite` | lógico | variação maior que a margem; variação conclusiva perto da margem (Construção) |
| `status_variacao` | texto | `conclusiva`, `no limite da margem` ou `dentro da margem` |
| `variacao_texto` | texto | texto do rótulo da tela 5 (ex.: "+11,8 ±5,8") |

Rótulos de porte, do Cetic para o painel (11/12/2026: "250 ou mais pessoas" passou a "250 pessoas ou mais"):

| Cetic (`recorte`) | Painel (`rotulo`) |
|---|---|
| De 10 a 49 pessoas ocupadas | 10 a 49 pessoas |
| De 50 a 249 pessoas ocupadas | 50 a 249 pessoas |
| De 250 pessoas ocupadas ou mais | 250 pessoas ou mais |

O painel compara `rotulo` com um texto em duas medidas: "Cor barra T5" (barra roxa: Informação e comunicação, 250 pessoas ou mais, Norte) e "Composição" (Serviços (3 setores)). Ao trocar um rótulo aqui, troque também no `gerar_pbip.py`.

### `data/marts/microsoft_ai_diffusion.parquet` — Microsoft AI Diffusion, atualização do 2º tri. de 2026 (148 linhas)
| Coluna | Tipo | O que é |
|---|---|---|
| `economia`, `economia_pt` | texto | nome no arquivo da Microsoft e em português |
| `tipo` | texto | `Brasil`, `América Latina`, `Outros` ou `Mundo` |
| `america_latina` | lógico | um dos 19 países de língua espanhola ou portuguesa do arquivo |
| `posicao_mundo` | inteiro | posição entre as 147 economias no 2º tri. de 2026 (vazio no Mundo) |
| `h1_2025`, `h2_2025`, `q1_2026`, `q2_2026` | número | % da população de 15 a 64 anos que usou IA (telemetria, sem margem) |

A linha `Mundo` vem da tabela de regiões do relatório em PDF (ponderada pela população de 15 a 64 anos), não do CSV.
