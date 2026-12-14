# O que cada número mede

Regra: só comparar números que contam **o mesmo tipo de pessoa, no mesmo período, com o mesmo denominador**.

## Números do projeto

| Número | Fonte | Quem é contado (denominador) | Período | Como foi medido | Uso no projeto |
|---|---|---|---|---|---|
| **32,5% usaram IA generativa** (± 2,1) | TIC Domicílios 2025, C13A | Usuários de internet de 10 anos ou mais (`C3 = 1`); 18.045 entrevistados | 2025 (coleta da TIC); "nos últimos 3 meses" | Pesquisa domiciliar oficial, amostra probabilística, pesos calibrados à PNAD | Perguntas 1, 2 e 5 |
| **Finalidade de uso** (C13B) | TIC Domicílios 2025 | Usuários de internet que usaram IA (`C3 = 1` e `C13A = 1`) | idem | idem | Pergunta 3 |
| **Motivo de não uso** (C13C) | TIC Domicílios 2025 | Usuários de internet que não usaram IA (`C3 = 1` e `C13A = 0`) | idem | idem | Pergunta 4 |
| **20,2% usam IA** | Microsoft AI Diffusion Report | Pessoas de 15 a 64 anos no Brasil (população toda, não só usuários de internet) | 2º trimestre de 2026 | Telemetria dos produtos da própria Microsoft, ajustada por modelo. Estimativa de empresa, não estatística oficial | Só contexto (Brasil em 58º de 147 países) |

## Por que a TIC dá 32,5% e a Microsoft 20,2% — e os dois podem estar certos
1. **Denominador diferente.** A TIC divide por quem usa internet; a Microsoft, pela população de 15 a 64 anos, inclusive quem não usa internet. Um denominador maior baixa a porcentagem.
2. **Faixa etária diferente.** A TIC inclui pessoas de 10 a 14 anos e de 65 ou mais; a Microsoft, não.
3. **Método diferente.** A TIC pergunta às pessoas (autodeclaração). A Microsoft infere o uso a partir de sinais dos próprios produtos e ajusta por modelo.
4. **Período diferente.** 2025 (TIC) × 2º trimestre de 2026 (Microsoft), num fenômeno que cresce rápido.

**Consequência:** nunca colocar os dois números no mesmo gráfico nem calcular diferença entre eles. A Microsoft aparece só em texto, com a fonte e a ressalva "mede outra coisa".

## Universo da análise própria × tabelas publicadas
| Pergunta | Universo nas tabelas do Cetic | Universo no projeto | Diferença |
|---|---|---|---|
| Uso de IA (M1) | `C3 = 1` | `C3 = 1` | nenhuma |
| Finalidade (M2) | `C13A = 1`, sem filtrar `C3` | `C3 = 1` e `C13A = 1` | < 0,2 ponto |
| Motivo de não uso (M3) | `C13A = 0`, sem filtrar `C3` | `C3 = 1` e `C13A = 0` | < 1 ponto |

O projeto usa `C3 = 1` em todas as perguntas para que todas falem do mesmo grupo de pessoas. A reprodução das tabelas publicadas, com o universo do Cetic, fica como conferência (Fase 4, `excel/conferencia.xlsx`).

## Grupos de trabalho
| Recorte | Definição | Observação |
|---|---|---|
| Força de trabalho | `PEA` 1–4 | Inclui quem só procura trabalho; é o recorte publicado na M1 |
| Ocupados | `PEA` 1–3 | Recorte da pergunta 5 |
| Formal / informal | `TIPO_OCUP` 1 / 2 | Só para ocupados |

A TIC não informa a ocupação (profissão, CBO). O projeto fala de *ocupados*, não de *ocupações*.

## Incerteza
Toda proporção é ponderada por `PESO` e acompanhada de margem de erro de 95% calculada com os 200 pesos de réplica: `var = 1,3009 × Σ(θᵣ − θ̄)² / (R − 1)`, R = 200, θ̄ = média das réplicas. O fator 1,3009 reproduz as margens publicadas nas tabelas M1, M2 e M3 e foi confirmado pelo Cetic.br (`scale = 0.00653728727167566`, equivalente a 1,3009 × 1/199).
