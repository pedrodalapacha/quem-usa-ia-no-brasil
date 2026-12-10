"""Pergunta 2: regressão logística ponderada e efeitos marginais médios (AME).

Especificação registrada em docs/go_no_go.md (10/12/2026) ANTES de rodar.
Este módulo só executa o que está lá; mudar algo aqui exige registrar lá antes.

Ideia em uma linha: o modelo estima a chance de usar IA de cada pessoa a partir
do perfil dela; o efeito marginal de "Superior vs Médio" é a diferença média,
em pontos percentuais, entre a chance prevista com Superior e com Médio,
mantendo todo o resto do perfil igual.

Incerteza: o modelo é reajustado com cada um dos 200 pesos de réplica do Cetic,
e a variância sai da dispersão dos 200 AMEs, como nas proporções
(var = fator × Σ(AMEᵣ − média)² / 199).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from statsmodels.stats.multitest import multipletests

from estimativas import FATOR_CETIC, REPS, Z_95

# ---------------------------------------------------------------------------
# Especificação (igual à tabela do go_no_go.md)
# ---------------------------------------------------------------------------
# Cada variável: (categoria de referência, categorias reportadas)
VARIAVEIS: dict[str, tuple[str, list[str]]] = {
    "Classe": ("C", ["A+B", "DE"]),
    "Escolaridade": ("Médio", ["Até fundamental", "Superior"]),
    "Faixa etária": ("25 a 34", ["10 a 15", "16 a 24", "35 a 44", "45 a 59", "60 ou mais"]),
    "Sexo": ("Masculino", ["Feminino"]),
    "Área": ("Urbana", ["Rural"]),
    "Região": ("Sudeste", ["Nordeste", "Sul", "Norte", "Centro-Oeste"]),
    # "Outras ou NR" entra no modelo como controle, mas não é reportada
    "Cor ou raça": ("Branca", ["Preta", "Parda"]),
    "Ocupado": ("Não", ["Sim"]),
}
TODAS = list(VARIAVEIS)

FAIXAS = {
    "De 10 a 15 anos": "10 a 15",
    "De 16 a 24 anos": "16 a 24",
    "De 25 a 34 anos": "25 a 34",
    "De 35 a 44 anos": "35 a 44",
    "De 45 a 59 anos": "45 a 59",
    "De 60 anos ou mais": "60 ou mais",
}


def preparar(df: pd.DataFrame, juntar_10_24: bool = False) -> pd.DataFrame:
    """Recodifica as variáveis do modelo com as junções pré-registradas."""
    escolaridade = df["GRAU_INST_1_rot"].replace(
        {"Analfabeto/Educação Infantil": "Até fundamental", "Fundamental": "Até fundamental"}
    )
    raca = df["RACA_rot"].where(df["RACA_rot"].isin(["Branca", "Preta", "Parda"]), "Outras ou NR")
    faixa = df["FAIXA_ETARIA_rot"].map(FAIXAS)
    if juntar_10_24:
        faixa = faixa.replace({"10 a 15": "10 a 24", "16 a 24": "10 a 24"})
    return pd.DataFrame(
        {
            "Classe": df["classe_3"],
            "Escolaridade": escolaridade,
            "Faixa etária": faixa,
            "Sexo": df["SEXO_rot"],
            "Área": df["AREA_rot"],
            "Região": df["COD_REGIAO_2_rot"],
            "Cor ou raça": raca,
            "Ocupado": np.where(df["ocupado"], "Sim", "Não"),
        },
        index=df.index,
    )


def especificacao(
    variaveis: list[str], juntar_10_24: bool, so_16_mais: bool = False
) -> dict[str, tuple[str, list[str]]]:
    """Referência e categorias reportadas de cada variável, já com as junções.

    so_16_mais: análise pós-hoc sem a faixa de 10 a 15 anos (ver go_no_go.md).
    """
    specs = {v: VARIAVEIS[v] for v in variaveis}
    if so_16_mais and "Faixa etária" in specs:
        ref, rep = specs["Faixa etária"]
        specs["Faixa etária"] = (ref, [c for c in rep if c != "10 a 15"])
    if juntar_10_24 and "Faixa etária" in specs:
        ref, rep = specs["Faixa etária"]
        specs["Faixa etária"] = (ref, ["10 a 24"] + [c for c in rep if c not in ("10 a 15", "16 a 24")])
    return specs


class Modelo:
    """Um modelo da especificação: universo (o df recebido), variáveis e junções.

    juntar_10_24: no modelo só de ocupados, 10–15 anos (n = 175) junta com 16–24.
    """

    def __init__(
        self, df: pd.DataFrame, variaveis: list[str], juntar_10_24: bool = False, so_16_mais: bool = False
    ):
        if so_16_mais:
            df = df[df["FAIXA_ETARIA_rot"] != "De 10 a 15 anos"]
        X = preparar(df, juntar_10_24)[variaveis]
        self.specs = especificacao(variaveis, juntar_10_24, so_16_mais)
        assert not X.isna().any().any(), "há valores faltando nas variáveis do modelo"

        # Matriz de dummies: uma coluna por categoria, menos a referência
        blocos, self.colunas_var = [], {}
        for v, (ref, reportadas) in self.specs.items():
            cats = [c for c in sorted(X[v].unique()) if c != ref]
            assert set(reportadas) <= set(cats), f"categoria reportada ausente em {v}"
            d = pd.DataFrame({f"{v}={c}": (X[v] == c).astype(float) for c in cats}, index=X.index)
            blocos.append(d)
            self.colunas_var[v] = list(d.columns)
        self.X = pd.concat([pd.Series(1.0, index=X.index, name="const")] + blocos, axis=1)
        self.y = df["usa_ia"].to_numpy(float)
        self.pesos = df["PESO"].to_numpy(float)
        self.pesos_rep = df[REPS].to_numpy(float)
        self.n = len(df)
        # n por categoria, para conferir a regra (n ≥ 300) no notebook
        self.contagens = pd.concat(
            {v: X[v].value_counts() for v in self.specs}, names=["variavel", "categoria"]
        ).rename("n")

    # -- ajuste -------------------------------------------------------------
    def _ajustar(self, w: np.ndarray) -> np.ndarray:
        """Coeficientes da logística ponderada. Pesos normalizados (média 1):
        não muda os coeficientes, só evita números enormes na otimização."""
        w = w / w.mean()
        glm = sm.GLM(self.y, self.X.to_numpy(), family=sm.families.Binomial(), freq_weights=w)
        return glm.fit().params

    def _ames(self, beta: np.ndarray, w: np.ndarray) -> dict[str, float]:
        """AME de cada categoria reportada, em pontos percentuais.

        Para todo mundo: chance prevista com a categoria menos chance prevista
        com a referência (o resto do perfil fica como é). Média ponderada.
        """
        Xm = self.X.to_numpy()
        cols = list(self.X.columns)
        saida = {}
        for v, (ref, reportadas) in self.specs.items():
            Xr = Xm.copy()
            Xr[:, [cols.index(c) for c in self.colunas_var[v]]] = 0.0  # todos na referência
            p0 = 1 / (1 + np.exp(-Xr @ beta))
            for cat in reportadas:
                Xc = Xr.copy()
                Xc[:, cols.index(f"{v}={cat}")] = 1.0
                p1 = 1 / (1 + np.exp(-Xc @ beta))
                saida[f"{v}: {cat} vs {ref}"] = 100 * np.average(p1 - p0, weights=w)
        return saida

    def rodar(self) -> "Resultado":
        """Ajusta com o peso principal e com as 200 réplicas."""
        beta = self._ajustar(self.pesos)
        principal = self._ames(beta, self.pesos)
        replicas = []
        for r in range(self.pesos_rep.shape[1]):
            w = self.pesos_rep[:, r]
            replicas.append(self._ames(self._ajustar(w), w))
        razao_chances = pd.Series(np.exp(beta), index=self.X.columns).drop("const")
        return Resultado(pd.Series(principal), pd.DataFrame(replicas), self.n, razao_chances)


class Resultado:
    """AMEs do peso principal + AMEs das 200 réplicas."""

    def __init__(self, ame: pd.Series, replicas: pd.DataFrame, n: int, razao_chances: pd.Series):
        self.ame, self.replicas, self.n, self.razao_chances = ame, replicas, n, razao_chances

    def tabela(self, fator: float = FATOR_CETIC) -> pd.DataFrame:
        """AME, margem (IC 95%), p-valor e Holm sobre o número de efeitos do modelo."""
        r = self.replicas
        ep = np.sqrt(fator * ((r - r.mean()) ** 2).sum() / (len(r) - 1))
        p = 2 * norm.sf(np.abs(self.ame / ep))
        rejeita, p_holm, _, _ = multipletests(p, alpha=0.05, method="holm")
        return pd.DataFrame(
            {
                "efeito_pp": self.ame,
                "margem_pp": Z_95 * ep,
                "ic_inf": self.ame - Z_95 * ep,
                "ic_sup": self.ame + Z_95 * ep,
                "p_valor": p,
                "p_holm": p_holm,
                "significativo_holm": rejeita,
            }
        )


def comparar_mediacao(com: Resultado, sem: Resultado, fator: float = FATOR_CETIC) -> pd.DataFrame:
    """Quanto do efeito da escolaridade some quando "ocupado" entra no modelo.

    Diferença = AME sem ocupado − AME com ocupado. A margem da diferença usa as
    mesmas réplicas nos dois modelos (a dispersão da diferença réplica a réplica).
    Descritivo, não é estimativa causal de mediação.
    """
    linhas = [k for k in com.ame.index if k.startswith("Escolaridade")]
    dif = sem.ame[linhas] - com.ame[linhas]
    dif_r = sem.replicas[linhas] - com.replicas[linhas]
    margem = Z_95 * np.sqrt(fator * ((dif_r - dif_r.mean()) ** 2).sum() / (len(dif_r) - 1))
    return pd.DataFrame(
        {
            "sem_ocupado_pp": sem.ame[linhas],
            "com_ocupado_pp": com.ame[linhas],
            "diferenca_pp": dif,
            "margem_diferenca_pp": margem,
            "parcela_pela_ocupacao_%": 100 * dif / sem.ame[linhas],
        }
    )


def diferenca_bruta(
    df: pd.DataFrame, variaveis: list[str], juntar_10_24: bool = False, so_16_mais: bool = False
) -> pd.Series:
    """Diferença simples (sem ajuste) entre a categoria e a referência, em pp.
    Serve para comparar com o AME: quanto do gap bruto sobra depois de
    controlar pelo resto do perfil."""
    if so_16_mais:
        df = df[df["FAIXA_ETARIA_rot"] != "De 10 a 15 anos"]
    X = preparar(df, juntar_10_24)

    def taxa(v: str, cat: str) -> float:
        m = (X[v] == cat).to_numpy()
        return 100 * np.average(df["usa_ia"].to_numpy()[m], weights=df["PESO"].to_numpy()[m])

    saida = {}
    for v, (ref, reportadas) in especificacao(variaveis, juntar_10_24, so_16_mais).items():
        for cat in reportadas:
            saida[f"{v}: {cat} vs {ref}"] = taxa(v, cat) - taxa(v, ref)
    return pd.Series(saida)
