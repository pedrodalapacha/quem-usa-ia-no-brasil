# Quem usa IA no Brasil, e o que falta para o resto usar

> 🚧 Projeto em andamento — Fase 1 (entendimento e checagem dos dados) concluída em dezembro de 2026.

Análise dos microdados da **TIC Domicílios 2025** (Cetic.br) sobre o uso de ferramentas de IA generativa no Brasil.

**Cliente fictício:** o RH de uma empresa média que está decidindo um programa de capacitação em IA.

## Perguntas
1. Quantos usam IA generativa e quem são (classe, escolaridade, idade, sexo, área, região)?
2. O que pesa mais quando os outros fatores são mantidos constantes?
3. Para que usam?
4. Por que os outros não usam — e quais dessas barreiras um treinamento resolve?
5. Como é esse retrato entre os ocupados?

## Status
- [x] Fase 0 — preparação do ambiente
- [x] Fase 1 — checagem da base: proporções e margens de erro das tabelas oficiais reproduzidas a partir dos microdados ([docs/go_no_go.md](docs/go_no_go.md))
- [ ] Coleta, tratamento, SQL, análises, Power BI, validação e relatório

## Documentação
- [O que cada número mede](docs/medidas.md)
- [Dicionário de dados](docs/dicionario_de_dados.md)
- [Glossário](docs/glossario.md)
- [Licenças](docs/licencas.md)
- [Diário do projeto](docs/diario.md)

## Dados
Os microdados não estão neste repositório. Fonte: Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, base de microdados de indivíduos v1.1, licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Download em [cetic.br/pt/microdados](https://cetic.br/pt/microdados/). Proporções e margens recalculadas pelo autor.

## Uso de IA neste projeto
O projeto é desenvolvido com apoio do Claude Code (Anthropic) para código, conferência de dados e documentação. Decisões de escopo, método e interpretação são do autor.

**Autor:** Pedro Christo Reis — [LinkedIn](https://www.linkedin.com/in/pedro-christo-reis-9001b62b4/)
