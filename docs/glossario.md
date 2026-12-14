# Glossário

Termos usados no projeto, em linguagem para quem não é especialista.

| Termo | O que significa aqui |
|---|---|
| **IA generativa** | Ferramenta que cria texto, imagem ou resposta a partir de um pedido, como ChatGPT, Copilot, Gemini ou a Meta IA do WhatsApp. É o que a pergunta C13A da TIC mede. |
| **Usuário de internet** | Pessoa de 10 anos ou mais que usou a internet nos últimos 3 meses (`C3 = 1`). É o denominador da pergunta 1: "32,5% dos usuários de internet usaram IA". |
| **Denominador** | O "de quantos" de uma porcentagem. 32,5% dos usuários de internet não é o mesmo que 32,5% dos brasileiros. |
| **Microdados** | A base com uma linha por entrevistado, em vez das tabelas já prontas. Permite cruzamentos que a publicação não traz. |
| **Peso amostral** | Quantas pessoas da população cada entrevistado representa. Um entrevistado com peso 8.000 "vale" por 8.000 brasileiros. Por isso nunca se contam linhas: soma-se o peso. |
| **Proporção ponderada** | Porcentagem calculada somando os pesos, e não contando entrevistados. |
| **Pesos replicados (bootstrap)** | 200 versões alternativas do peso, cada uma simulando uma nova amostra sorteada. A variação do resultado entre as 200 versões mede a incerteza. |
| **Margem de erro** | Quanto o número pode variar por ser de uma amostra, com 95% de confiança. "32,5% ± 2,1" quer dizer algo entre 30,4% e 34,6%. |
| **Intervalo de confiança** | A faixa formada pelo número ± a margem de erro. |
| **Fator 1,3009** | Ajuste na variância que reproduz exatamente as margens publicadas pelo Cetic. Vale para a TIC Domicílios 2025 (indivíduos) e foi confirmado pelo Cetic.br. |
| **Regra para grupos pequenos** | Um grupo só aparece sozinho se tiver pelo menos 300 entrevistados e margem de no máximo ±7,5 pontos. Senão, junta com o vizinho que faz sentido (ex.: classes A e B). |
| **Diferença não conclusiva** | Quando os intervalos de dois grupos se sobrepõem, não se pode afirmar que um é maior que o outro. |
| **Classe econômica (Critério Brasil 2015)** | Classificação A, B, C, DE pela posse de bens, escolaridade do chefe e acesso a serviços, não pela renda declarada. |
| **Força de trabalho** | Quem trabalha ou procurou trabalho nos últimos 30 dias (`PEA` 1 a 4). |
| **Ocupados (no painel, "quem trabalha")** | Quem trabalha, com ou sem remuneração, inclusive afastados (`PEA` 1 a 3). Inclui autônomos e empregadores, por isso o painel não diz "empregados". Exclui quem só está procurando. |
| **Formal / informal** | Agrupamento do Cetic (`TIPO_OCUP`) baseado em carteira assinada e contribuição ao INSS. |
| **Regressão logística ponderada** | Modelo que estima a chance de alguém usar IA considerando vários fatores ao mesmo tempo (classe, escolaridade, idade…), usando os pesos amostrais. |
| **Efeito marginal** | Quantos pontos percentuais a probabilidade de usar IA muda ao trocar um fator, mantendo os outros iguais. Ex.: "ter ensino superior, comparado a ter ensino médio, está associado a +X pontos". Mais fácil de ler que a razão de chances. |
| **Razão de chances** | Outra forma de apresentar o resultado da regressão logística ("chance 2,3 vezes maior"). Não usada nas telas por ser fácil de confundir com "probabilidade 2,3 vezes maior". |
| **Associação × causa** | Os dados mostram que grupos diferentes usam IA em níveis diferentes. Não provam que a escolaridade *causa* o uso. |
| **Não conhecer ou não saber usar** | Motivos de não uso ligados a conhecimento (não conhecer a ferramenta, não saber usar), separados da falta de interesse e da preocupação com privacidade. Nos notebooks antigos aparece como "barreira treinável". |
| **Telemetria (Microsoft)** | Estimativa feita a partir do uso dos produtos da Microsoft, não de entrevistas. Não tem margem de erro e mede outra coisa que a TIC; por isso os números não se comparam. |
| **Indicador H9 (TIC Empresas)** | Empresas com 10 ou mais pessoas ocupadas que usaram IA. A pergunta só é feita a empresas com área ou especialista de TI, e o percentual é sobre todas as empresas. |
| **Variação conclusiva** | Diferença entre dois anos maior que a sua margem, √(m₂₀₂₄² + m₂₀₂₅²). |
