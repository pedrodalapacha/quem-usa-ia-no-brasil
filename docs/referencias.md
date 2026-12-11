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

### TIC Empresas 2024 e 2025 — tabelas e base por empresa v1.0 (Cetic.br/NIC.br)
**Dados de:** 11/12/2026 (download pelo `src/coleta_tic.py --base empresas`; horários em `data/raw/tic_empresas_{ano}/manifesto.json`). **Licença:** CC BY 4.0. Universo: empresas com 10 ou mais pessoas ocupadas. Indicador usado: H9 (uso de inteligência artificial), perguntado só a empresas com área ou especialista de TI.

| Ano | Arquivo | Origem | Bytes | SHA-256 |
|---|---|---|---|---|
| 2024 | Tabelas publicadas (ZIP) | https://cetic.br/media/microdados/875/tic_empresas_2024_tabela_xlsx_v1.0.zip | 521.731 | `7e49870288a0a9c4a2988da952ae8e9ce9cbafbf398fd83c1386424d71bfde66` |
| 2024 | Base por empresa: microdados, dicionário e tabelas (ZIP) | https://cetic.br/media/microdados/907/tic_empresas_2024_p%C3%B3s_cec_base_de_microdados.zip | 5.056.157 | `efe289b01eecc4296bcb64f1b4ee193361c7046ade955a2008b926899b419921` |
| 2024 | Questionário (PDF) | https://cetic.br/media/microdados/872/tic_empresas_2024_questionario_v1.0.pdf | 397.960 | `b4dc901bf89423a4391ce1b0fe06296a23e6f120ef860db127a350ace775f87d` |
| 2024 | Relatório metodológico (PDF) | https://cetic.br/media/microdados/874/tic_empresas_2024_relatorio_metodologico_v1.0.pdf | 513.816 | `95d8249ddc26290da5968d268f3897b23d9d8c0c22dbd2001b4adb2d5c06c5a2` |
| 2025 | Tabelas publicadas (ZIP) | https://cetic.br/media/microdados/1039/tic_empresas_2025_tabelas_xlsx_v1.0.zip | 449.667 | `09a8c1290734b7d57f8a1d4fd304d6b0d96edbe006ec00aa087b9024bb1da086` |
| 2025 | Base por empresa: microdados, dicionário e tabelas (ZIP) | https://cetic.br/media/microdados/1037/tic_empresas_2025_p%C3%B3s_cec_base_de_microdados.zip | 5.131.289 | `578cbe2df0f607753dc27e185360866dbb4f73776d3a49d597ac94eeb59fad16` |
| 2025 | Questionário (PDF) | https://cetic.br/media/microdados/1040/tic_empresas_2025_questionario_v1.0.pdf | 789.171 | `3b14fd08b70e0748c92991c57510b7768594233e3739827157d654855c83a0da` |
| 2025 | Relatório metodológico (PDF) | https://cetic.br/media/microdados/1084/tic_empresas_2025_relatorio_metodologico_v1.0.pdf | 514.920 | `16c4f31cd24b9780ec957b11a4343ba2116842505754bfe28f50e33b7bd8ac2d` |

Citação: Cetic.br/NIC.br. Pesquisa sobre o uso das tecnologias de informação e comunicação nas empresas brasileiras — TIC Empresas 2024 e 2025. 2025 e 2026. *(Conferir antes da publicação o formato de citação recomendado pelo Cetic.br.)*

### Microsoft AI Diffusion Report (só um número de contexto)
- Repositório: https://github.com/microsoft/ai-diffusion-report, arquivo `data/AI_Diffusion_Q22026_Update.csv`. Licença MIT.
- Número usado: Brasil 20,2% da população de 15 a 64 anos, 58º de 147 economias, 2º trimestre de 2026.
- **Dados de:** conferido em 10/12/2026 (registro em `docs/go_no_go.md`); o arquivo não é baixado pelo projeto.
- Metodologia: arXiv:2511.02781.

## Método
- Lumley, T. (2010). *Complex surveys: A guide to analysis using R*. John Wiley & Sons. — pesos de réplica e função `svrepdesign`, usada pelo Cetic.
- Opsomer, J. D., & Erciulescu, A. L. (2021). Replication variance estimation after sample-based calibration. *Survey Methodology*, 47(2), 265–277. — citado no relatório metodológico da TIC para as réplicas calibradas.
