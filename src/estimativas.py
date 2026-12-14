"""
Estimativas ponderadas com margem de erro por pesos replicados — TIC Domicílios 2025

Pergunta que este módulo responde:
    Qual é a proporção de um grupo e quão incerta ela é, do mesmo jeito que o Cetic.br calcula?

Método (relatório metodológico TIC Domicílios 2025, p. 54–55; conferido contra as tabelas M1, M2 e M3):
    1. Estimativa pontual: θ̂ = Σ(PESO · y) / Σ(PESO).
    2. A mesma conta com cada um dos 200 pesos de réplica (rep1..rep200) dá θ₁ … θ₂₀₀.
    3. Variância: var = FATOR × Σ(θᵣ − θ̄)² / (R − 1), com R = 200 e θ̄ = média das 200 réplicas.
    4. Margem de erro (95%) = 1,96 × √var.

    FATOR = 1,3009 reproduz até a 4ª casa as margens publicadas em M1, M2 e M3 e foi confirmado
    pelo Cetic.br: scale = 0.00653728727167566 = 1,3009 × 1/199 (ver docs/dicionario_de_dados.md).

Regra para grupos pequenos (docs/go_no_go.md): um grupo só aparece sozinho com
n ≥ 300 entrevistados E margem ≤ 7,5 pontos percentuais.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

REPS = [f"rep{i}" for i in range(1, 201)]
FATOR_CETIC = 1.3009  # confirmado pelo Cetic.br (TIC Domicílios 2025, indivíduos)
Z_95 = 1.96
N_MINIMO = 300
MARGEM_MAXIMA = 7.5  # pontos percentuais


@dataclass
class Estimativa:
    proporcao: float  # em %
    margem: float     # em pontos percentuais, 95%
    n: int            # entrevistados com resposta válida

    @property
    def intervalo(self) -> tuple[float, float]:
        return self.proporcao - self.margem, self.proporcao + self.margem

    @property
    def passa_regra(self) -> bool:
        return self.n >= N_MINIMO and self.margem <= MARGEM_MAXIMA


def proporcao(df: pd.DataFrame, y: str, peso: str = "PESO", fator: float = FATOR_CETIC) -> Estimativa:
    """Proporção ponderada de y (0/1) com margem de erro por pesos replicados.

    Linhas com y vazio (não perguntado) ficam fora do denominador.
    O universo (ex.: usuários de internet) deve ser filtrado antes de chamar a função.
    """
    base = df[df[y].notna()]
    valores = base[y].to_numpy(dtype=float)
    p = (valores * base[peso]).sum() / base[peso].sum()
    pesos_rep = base[REPS].to_numpy(dtype=float)
    soma_rep = pesos_rep.sum(axis=0)
    # Réplica em que nenhum entrevistado do grupo foi sorteado: estimativa indefinida (0/0), fica de fora.
    # Mesmo tratamento da macro SQL (sql/00_base.sql). Só ocorre em grupos minúsculos.
    with np.errstate(invalid="ignore", divide="ignore"):
        p_rep = np.where(soma_rep > 0, (pesos_rep * valores[:, None]).sum(axis=0) / soma_rep, np.nan)
    var = fator * np.nansum((p_rep - np.nanmean(p_rep)) ** 2) / (len(REPS) - 1)
    return Estimativa(100 * p, 100 * Z_95 * np.sqrt(var), len(base))


def proporcao_por_grupo(df: pd.DataFrame, y: str, grupo: str) -> pd.DataFrame:
    """Aplica proporcao() a cada categoria de `grupo` e marca quem passa na regra."""
    linhas = []
    for categoria, sub in df.groupby(grupo, sort=True):
        e = proporcao(sub, y)
        linhas.append({grupo: categoria, "n": e.n, "proporcao": e.proporcao, "margem": e.margem,
                       "passa_regra": e.passa_regra})
    return pd.DataFrame(linhas)
