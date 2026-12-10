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

### Armadilhas encontradas
1. **Denominador da C13A.** A C13A foi respondida também por 1.130 não usuários (`C3` = 2, 3 ou 99). O universo oficial ("usuários de internet") é **`C3 == 1`** (n = 18.045). O filtro `C13A != 99` (n = 19.175) dá 31,8% em vez dos 32,5% publicados.
2. **Vírgula decimal** no CSV (ver acima).
3. **`GRAU_INST_1 = 1`** dá 0,04% (2 "sim" em 472 usuários): é real, não erro de código. O grupo é quase todo de 60 anos ou mais. Publicado: 0,0418%.

### Pesos replicados: como o Cetic calcula a margem de erro
Fonte: relatório metodológico, p. 54–55. Método de replicação bootstrap (`as.svrepdesign`, pacote `survey` do R), 200 réplicas, margem = 1,96 × erro padrão.

**Conferência contra a tabela M1** (C13A, usuários de internet):
- **Proporções: reproduzidas com exatidão** (diferença < 0,01 ponto em todos os 23 grupos publicados).
- **Margens:** a fórmula padrão `var = Σ(θᵣ − θ̄)² / (R − 1)` dá margens ~12% menores que as publicadas. A razão de variâncias publicada/calculada é **1,3009, constante** em todos os grupos da M1 (total, área, região, sexo, instrução, idade, classe).
- Na M2 (finalidade) a razão é ~1,25, mas ali o denominador ainda não foi reproduzido. **Pendente.**

**Decisão provisória:** usar `var = 1,3009 × Σ(θᵣ − θ̄)² / (R − 1)`, que reproduz a M1 até a 4ª casa. É a opção conservadora (intervalos mais largos). Status: **empírico, não documentado pelo Cetic** — confirmar com o Cetic antes da publicação.
