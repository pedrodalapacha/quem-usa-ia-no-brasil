# Referências

## Dados

### TIC Domicílios 2025 — base de indivíduos v1.1 (Cetic.br/NIC.br)
**Dados de:** 10/12/2026 (download pelo `src/coleta_tic.py`; os horários exatos ficam em `data/raw/tic_domicilios_2025/manifesto.json`). **Licença:** CC BY 4.0.

| Arquivo | Origem | Bytes | SHA-256 |
|---|---|---|---|
| Microdados (CSV) | https://cetic.br/media/microdados/1131/tic_domicilios_2025_individuos_base_de_microdados_v1.1.csv | 45.841.951 | `9039374115042884377c78f00275e0fb896bab82dba41dd977c4d8077e97a469` |
| Dicionário de variáveis (XLSX) | https://cetic.br/media/microdados/1130/tic_domicilios_2025_individuos_dicionario_de_variaveis_v1.1.xlsx | 39.284 | `a9225afff53deb617aa61a57c5a909d802720a45ae370c0ecc7952bd496afa24` |
| Tabelas publicadas (ZIP) | https://cetic.br/media/microdados/986/tic_domicilios_2025_individuos_tabelas_xlsx_v1.0.zip | 1.030.221 | `0070bed011149b7ebaa39571eaea7dd453f2d421d3e7b7cd11a3b1304ee7c6a3` |
| Relatório metodológico (PDF) | https://cetic.br/media/microdados/1026/tic_domicilios_2025_relatorio_metodologico_v1.0.pdf | 1.569.812 | `ba623fad92c9e7c7d0015186dd3df4e255992ab93e6716f9b2b5be824383f3a2` |

Citação: Cetic.br/NIC.br. Pesquisa TIC Domicílios 2025 — microdados de indivíduos, versão 1.1. 2026. *(Conferir antes da publicação o formato de citação recomendado pelo Cetic.br.)*

### Microsoft AI Diffusion Report (só um número de contexto)
- Repositório: https://github.com/microsoft/ai-diffusion-report, arquivo `data/AI_Diffusion_Q22026_Update.csv`. Licença MIT.
- Número usado: Brasil 20,2% da população de 15 a 64 anos, 58º de 147 economias, 2º trimestre de 2026.
- **Dados de:** conferido em 10/12/2026 (registro em `docs/go_no_go.md`); o arquivo não é baixado pelo projeto.
- Metodologia: arXiv:2511.02781.

## Método
- Lumley, T. (2010). *Complex surveys: A guide to analysis using R*. John Wiley & Sons. — pesos de réplica e função `svrepdesign`, usada pelo Cetic.
- Opsomer, J. D., & Erciulescu, A. L. (2021). Replication variance estimation after sample-based calibration. *Survey Methodology*, 47(2), 265–277. — citado no relatório metodológico da TIC para as réplicas calibradas.
