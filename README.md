# Quem usa IA no Brasil, e o que falta para o resto usar

> 🚧 **Em construção.** Fase 1 (checagem dos dados) concluída em dezembro de 2026.

**Pergunta central:** quem usa ferramentas de IA generativa no Brasil, o que explica as diferenças entre os grupos e quais barreiras um programa de capacitação poderia resolver?

## O que já foi feito
- **Reprodução das tabelas oficiais.** As tabelas M1 (uso de IA), M2 (finalidade) e M3 (motivos de não uso) do Cetic.br foram recalculadas a partir dos microdados: as proporções batem até a 4ª casa decimal; as margens de erro também, com um fator de escala na variância (1,3009) ainda em confirmação com o Cetic.br.
- **Universo único.** Todas as perguntas usam o mesmo grupo: usuários de internet de 10 anos ou mais (`C3 = 1`). As tabelas publicadas M2 e M3 usam outro universo; a diferença está documentada em [docs/medidas.md](docs/medidas.md).
- **Regra para grupos pequenos**, decidida antes da análise: um grupo só aparece sozinho com pelo menos 300 entrevistados e margem de erro de até ±7,5 pontos ([docs/go_no_go.md](docs/go_no_go.md)).
- **Pesos replicados.** Todas as margens de erro usam os 200 pesos de réplica bootstrap da pesquisa, e não a contagem de linhas ([docs/dicionario_de_dados.md](docs/dicionario_de_dados.md)).

## Fonte e licença
- **Dados:** Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, microdados de indivíduos v1.1 — licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Os dados não estão neste repositório; download em [cetic.br/pt/microdados](https://cetic.br/pt/microdados/).
- **Código:** licença [MIT](LICENSE).
