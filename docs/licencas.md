# Licenças

Escopo v6: o projeto processa uma única base (TIC Domicílios 2025) e cita um número da Microsoft como contexto.

| Fonte | Uso no projeto | Licença | O que a licença exige | Como cumprimos |
|---|---|---|---|---|
| **TIC Domicílios 2025**, microdados de indivíduos v1.1, dicionário, tabelas e relatório metodológico (Cetic.br/NIC.br) | Base de todas as análises | **CC BY 4.0** (conferido em cetic.br/pt/microdados/ em 10/12/2026) | Dar crédito, indicar a licença e dizer se houve alterações | Crédito no README, no relatório e no rodapé de cada tela: "Fonte: Cetic.br/NIC.br, TIC Domicílios 2025 (microdados v1.1), CC BY 4.0. Cálculos próprios." Os dados não são redistribuídos no Git: o script de coleta baixa da fonte |
| **Microsoft AI Diffusion Report** (github.com/microsoft/ai-diffusion-report) | Um número de contexto: Brasil 20,2%, 58º de 147 (2º tri de 2026) | MIT | Manter o aviso de copyright e de licença em cópias do software/dados | Não copiamos o arquivo; só citamos o número com a fonte. Se o CSV for baixado no futuro, o aviso MIT vai junto |

## Atribuição padrão (copiar)
> Fonte: Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, base de microdados de indivíduos v1.1. Licença CC BY 4.0 (creativecommons.org/licenses/by/4.0). Proporções e margens recalculadas pelo autor a partir dos microdados.

## Fontes que saíram do escopo
AI Index (CC BY-ND 4.0, sem obras derivadas), OIT, Eurostat, TIC Empresas, Banco Mundial, PNAD e Epoch AI saíram com as versões "escopo enxuto" e v6. Se voltarem como "próximos passos", conferir a licença de cada uma antes de usar.

## Este repositório
| O quê | Licença |
|---|---|
| **Código** (scripts, SQL, notebooks, tema do Power BI) | **MIT** — ver [`LICENSE`](../LICENSE) na raiz |
| **Dados da TIC Domicílios 2025** e números derivados deles (tabelas, gráficos, relatório) | Seguem a licença da fonte: **CC BY 4.0**, com crédito ao Cetic.br/NIC.br (ver "Atribuição padrão" acima) |
| **Tabelas analíticas `data/marts/*.parquet` e `excel/conferencia.xlsx`** (versionadas no Git) | **CC BY 4.0**: são obras derivadas da TIC Domicílios 2025 (proporções e margens por grupo recalculadas a partir dos microdados e, no Excel, comparadas às tabelas publicadas). Contêm só agregados por grupo, nenhuma linha de entrevistado. Crédito: Cetic.br/NIC.br, TIC Domicílios 2025; cálculos de Pedro Christo Reis |

A licença MIT vale só para o código do autor; ela não muda a licença dos dados do Cetic.br.
