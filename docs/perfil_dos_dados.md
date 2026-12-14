# Perfil dos dados — TIC Domicílios 2025 (indivíduos v1.1)

*Gerado por `src/tratamento_tic.py`. Não editar à mão: rode o script de novo.*

## Conferências do tratamento
- ✅ linhas lidas = 24.535 (esperado 24.535)
- ✅ QUEST é único (um registro por entrevistado)
- ✅ todos os pesos são positivos
- ✅ as 200 réplicas não têm valores vazios
- ✅ nenhum vazio no peso e nas variáveis categóricas
- ✅ todo código tem rótulo no dicionário (TIPO_OCUP = 99 tratado à parte) 
- ✅ todo usuário de internet respondeu à C13A
- ✅ uso de IA entre usuários = 32,4990% (M1 publicada: 32,4990%)
- ✅ margem de erro = 2,0741 (M1 publicada: 2,0741; fator 1,3009 confirmado pelo Cetic.br)
- ✅ parquet relido com o mesmo formato (24.535 × 256)

## Tamanho
- Entrevistados: **24.535**; usuários de internet (`C3 = 1`, universo do projeto): **18.045**.
- População representada (soma do `PESO`): 185,4 milhões de pessoas de 10 anos ou mais; usuários de internet: 157,5 milhões.
- Nenhuma linha removida no tratamento.

## Distribuição do peso amostral
| Mínimo | Mediana | Média | Máximo | Máximo / mediana |
|---|---|---|---|---|
| 0,8 | 2.205,9 | 7.556,9 | 873.038 | 396× |

- Distribuição muito assimétrica: a média é 3,4 vezes a mediana.
- **Tamanho efetivo de amostra (Kish):** 2.374 de 24.535 entrevistados (10%). Por causa da variação dos pesos, a amostra vale como uma amostra aleatória simples desse tamanho — uma das razões de as margens serem maiores do que uma conta ingênua sugeriria.
- Pesos de réplica: 32,9% dos valores são zero (área fora do sorteio daquela réplica), como esperado num bootstrap.
- Os 5 maiores pesos (de 551.989 a 873.038 pessoas por entrevistado) são de entrevistados da região Sudeste, área urbana, com idades entre 18 e 64 anos. Não foram removidos: pesos altos refletem o desenho da amostra (poucas entrevistas para uma população grande), não erro de dado.

## Entrevistados por grupo e regra para grupos pequenos (usuários de internet)
Um grupo só aparece sozinho com n ≥ 300 **e** margem ≤ 7,5 pontos. A margem é a da proporção de uso de IA do grupo (`src/estimativas.py`). "% da população" é ponderada pelo `PESO`. Por causa da variação dos pesos, um n alto não garante margem pequena.

**Classe (agrupada)**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| A+B | 1.821 | 21,6% | ±6,6 | ✅ |
| C | 8.652 | 52,9% | ±2,8 | ✅ |
| DE | 7.572 | 25,6% | ±2,3 | ✅ |

**Classe (original)**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| A | 117 | 1,9% | ±17,8 | ❌ n < 300 e margem > 7,5 |
| B | 1.704 | 19,7% | ±6,9 | ✅ |
| C | 8.652 | 52,9% | ±2,8 | ✅ |
| DE | 7.572 | 25,6% | ±2,3 | ✅ |

**Grau de instrução**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Analfabeto/Educação Infantil | 472 | 1,0% | ±0,1 | ✅ |
| Fundamental | 6.740 | 29,7% | ±2,4 | ✅ |
| Médio | 8.187 | 45,1% | ±2,7 | ✅ |
| Superior | 2.646 | 24,2% | ±5,1 | ✅ |

**Faixa etária**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| De 10 a 15 anos | 1.154 | 10,5% | ±5,5 | ✅ |
| De 16 a 24 anos | 2.792 | 16,6% | ±5,7 | ✅ |
| De 25 a 34 anos | 3.808 | 19,6% | ±4,7 | ✅ |
| De 35 a 44 anos | 3.016 | 19,3% | ±4,8 | ✅ |
| De 45 a 59 anos | 4.215 | 22,0% | ±3,8 | ✅ |
| De 60 anos ou mais | 3.060 | 11,9% | ±2,6 | ✅ |

**Sexo**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Feminino | 10.172 | 53,3% | ±2,8 | ✅ |
| Masculino | 7.873 | 46,7% | ±3,3 | ✅ |

**Área**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Rural | 3.304 | 10,6% | ±3,1 | ✅ |
| Urbana | 14.741 | 89,4% | ±2,3 | ✅ |

**Região**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Centro-Oeste | 2.604 | 8,1% | ±4,3 | ✅ |
| Nordeste | 6.088 | 25,8% | ±2,4 | ✅ |
| Norte | 4.443 | 8,1% | ±6,1 | ✅ |
| Sudeste | 2.649 | 42,5% | ±4,5 | ✅ |
| Sul | 2.261 | 15,6% | ±5,2 | ✅ |

**Cor ou raça**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Amarela | 445 | 1,7% | ±13,0 | ❌ margem > 7,5 |
| Branca | 4.624 | 33,7% | ±4,1 | ✅ |
| Indígena | 301 | 1,2% | ±14,1 | ❌ margem > 7,5 |
| Não respondeu | 365 | 1,4% | ±14,6 | ❌ margem > 7,5 |
| Parda | 9.587 | 48,1% | ±3,0 | ✅ |
| Preta | 2.723 | 13,9% | ±4,7 | ✅ |

**Ocupado (PEA 1–3)**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Não ocupado | 7.322 | 41,7% | ±2,4 | ✅ |
| Ocupado | 10.723 | 58,3% | ±3,1 | ✅ |

**Tipo de ocupação**

| Grupo | n | % da população | Margem (uso de IA) | Regra |
|---|---|---|---|---|
| Formal | 5.588 | 34,7% | ±3,8 | ✅ |
| Informal | 5.135 | 23,6% | ±4,6 | ✅ |
| Não se aplica | 7.322 | 41,7% | ±2,4 | ✅ |

## Respostas à C13A (usuários de internet, contagem sem peso)
| C13A | n |
|---|---|
| Não | 13.279 |
| Sim | 4.428 |
| Não sabe | 295 |
| Não respondeu | 43 |

## Arquivo gerado
`data/processed/tic_individuos.parquet` — 24.535 linhas × 256 colunas: as colunas originais usadas, os rótulos `*_rot` e as derivadas `usuario_internet`, `usa_ia`, `classe_3`, `ocupado`, `C13B_*_sim` e `C13C_*_sim`.
