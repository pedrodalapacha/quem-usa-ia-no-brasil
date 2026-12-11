"""
Go/no-go da TIC Empresas: indicador H9 (empresas que usaram inteligência artificial), 2024 e 2025.

Perguntas que este script responde:
    1. Qual a proporção de empresas que usaram IA, por porte, região e mercado de atuação,
       com a margem de erro publicada pelo Cetic, em 2024 e 2025?
    2. Cada recorte passa na regra de grupos pequenos para tabelas publicadas
       (margem ≤ ±7,5 pp E margem ≤ metade do valor)? Onde há microdados, também n ≥ 300?
    3. A proporção mudou de 2024 para 2025 além da margem de erro da diferença?
    4. A base por empresa reproduz as tabelas que vêm no mesmo arquivo (proporção e margem)?

Fontes: data/raw/tic_empresas_{2024,2025}/ (gerado por src/coleta_tic.py; dados de 11/12/2026).
    - tabelas/: tabelas publicadas v1.0 (8 mercados de atuação; porte declarado).
    - pos_cec/: base por empresa e suas tabelas, do arquivo
      tic_empresas_{ano}_pós_cec_base_de_microdados.zip, v1.0 (6 mercados, com transporte,
      imobiliárias/profissionais/administrativas e artes/outros serviços agrupados em
      "Serviços"; porte e mercado do cadastro).

Métodos e premissas:
    - Margem da diferença entre anos: √(m₂₀₂₄² + m₂₀₂₅²). É a margem (95%) de p₂₀₂₅ − p₂₀₂₄
      quando as duas amostras são independentes: as variâncias se somam, e a margem é
      1,96 × √(var₁ + var₂). NÃO é a soma das margens (m₁ + m₂, conservadora demais) nem a
      sobreposição de intervalos (que equivale à soma). Se houver empresas repetidas entre
      as edições (o relatório não informa), a covariância positiva reduziria a margem real,
      e o teste fica conservador.
    - "Cresceu" = diferença maior, em valor absoluto, que a margem da diferença.
    - n efetivo implícito = p(1−p)·1,96²/m²: estimativa nossa, já com o efeito do plano
      amostral; não é o número de entrevistas. Fica só neste script e no notebook, fora das telas.
    - Variância por réplicas (base por empresa): Σ(θᵣ − θ̄)²/199 sobre os 200 pesos de réplica. Um fator
      constante por ano, calibrado aqui contra as margens das tabelas do mesmo arquivo, reproduz as tabelas
      (mesma lógica do fator 1,3009 da TIC Domicílios).
    - H9 só foi perguntada a empresas com área ou especialista de TI; as tabelas dividem pelo
      total de empresas (quem não tem TI conta como "não usou").

Saída: data/processed/tic_empresas_h9.csv (uma linha por fonte × recorte).

Uso:
    python src/emp_gonogo.py
"""

import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ANOS = (2024, 2025)
REPS = [f"rep{i}" for i in range(1, 201)]

# Regra de grupos pequenos (docs/go_no_go.md)
MARGEM_MAX = 7.5      # pontos percentuais
N_MIN = 300           # entrevistas (só verificável com microdados)


def ler_h9(caminho: Path) -> pd.DataFrame:
    """Lê a aba H9 de uma tabela do Cetic e devolve (grupo, recorte, sim).

    A planilha muda de formato entre edições: em 2024 o grupo (PORTE, REGIÃO...) se repete
    em toda linha; em 2025 aparece só na primeira linha do bloco. Por isso o grupo é
    "carregado" para as linhas seguintes. O modo somente-leitura evita um erro de imagens
    quebradas nas tabelas da base por empresa; reset_dimensions corrige a dimensão declarada errada.
    """
    wb = openpyxl.load_workbook(caminho, read_only=True)
    ws = wb["H9"]
    ws.reset_dimensions()
    linhas, grupo = [], None
    for linha in ws.iter_rows(values_only=True):
        valores = [c for c in linha if c is not None]
        numeros = [c for c in valores if isinstance(c, (int, float))]
        textos = [c.strip() for c in valores if isinstance(c, str)]
        if len(numeros) < 2 or not textos:
            continue  # título, cabeçalho, fonte ou nota
        if textos[0].upper() == "TOTAL":
            grupo, recorte = "TOTAL", "Total"
        else:
            if len(textos) >= 2:
                grupo = textos[0].upper().replace(" CADASTRO", "")
            recorte = textos[-1]
        linhas.append({"grupo": grupo, "recorte": recorte, "sim": float(numeros[0])})
    wb.close()
    return pd.DataFrame(linhas)


def tabela_publicada(ano: int, fonte: str) -> pd.DataFrame:
    """Junta proporção e margem do H9 de uma fonte ('tabelas' ou 'pos_cec')."""
    pasta = RAIZ / "data" / "raw" / f"tic_empresas_{ano}" / fonte
    prefixo = f"tic_empresas_{ano}_" if fonte == "tabelas" else ""
    p = ler_h9(pasta / f"{prefixo}tabela_proporcao_v1.0.xlsx").rename(columns={"sim": "p"})
    m = ler_h9(pasta / f"{prefixo}tabela_margem_de_erro_v1.0.xlsx").rename(columns={"sim": "m"})
    if list(p.recorte) != list(m.recorte):
        raise ValueError(f"{ano}/{fonte}: recortes diferentes entre proporção e margem")
    return p.assign(m=m.m.values)


def microdados(ano: int) -> pd.DataFrame:
    caminho = RAIZ / "data" / "raw" / f"tic_empresas_{ano}" / "pos_cec" / "base_de_microdados_v1.0.csv"
    return pd.read_csv(caminho, sep=";", decimal=",", encoding="latin-1",
                       usecols=["COD_PORTE", "COD_REGIAO", "COD_CNAE", "H9_AGREG", "PESO", *REPS])


def mascaras(df: pd.DataFrame) -> list:
    """Na mesma ordem das tabelas da base por empresa: total, 3 portes, 5 regiões, 6 mercados."""
    return ([pd.Series(True, index=df.index)]
            + [df.COD_PORTE == k for k in (2, 3, 4)]
            + [df.COD_REGIAO == k for k in (1, 2, 3, 4, 5)]
            + [df.COD_CNAE == k for k in (1, 2, 3, 5, 6, 9)])


def reproduzir_pos_cec(ano: int, pub: pd.DataFrame) -> pd.DataFrame:
    """Recalcula p e a variância por réplicas na base; calibra o fator contra as margens publicadas."""
    df = microdados(ano)
    msks = mascaras(df)
    if len(msks) != len(pub):
        raise ValueError(f"{ano}: {len(pub)} recortes na tabela da base por empresa, {len(msks)} na base")
    linhas = []
    for msk in msks:
        s = df[msk]
        y = (s.H9_AGREG == 1).astype(float)
        p = 100 * np.average(y, weights=s.PESO)
        pr = np.array([100 * np.average(y, weights=s[r]) for r in REPS])
        linhas.append({"n": int(msk.sum()), "p_base": p, "var_rep": ((pr - pr.mean()) ** 2).sum() / 199})
    out = pd.concat([pub.reset_index(drop=True), pd.DataFrame(linhas)], axis=1)
    fatores = (out.m / 1.96) ** 2 / out.var_rep
    fator = float(fatores.median())
    out["m_base"] = 1.96 * np.sqrt(fator * out.var_rep)
    print(f"  {ano} base por empresa: |p base − p tabela| máx = {np.abs(out.p_base - out.p).max():.4f} pp; "
          f"fator na variância {fatores.min():.4f}–{fatores.max():.4f} (usado: {fator:.4f}); "
          f"|m base − m tabela| máx = {np.abs(out.m_base - out.m).max():.4f} pp")
    return out


def aplicar_regras(t: pd.DataFrame) -> pd.DataFrame:
    t = t.copy()
    t["passa_margem"] = t.m <= MARGEM_MAX
    t["passa_metade"] = t.m <= t.p / 2
    t["n_efetivo"] = (t.p / 100) * (1 - t.p / 100) * 1.96 ** 2 / (t.m / 100) ** 2
    if "n" in t:
        t["passa_n"] = t.n >= N_MIN
    return t


def comparar_anos(fonte: str, t24: pd.DataFrame, t25: pd.DataFrame) -> pd.DataFrame:
    chave = ["grupo", "recorte"]
    j = t24.merge(t25, on=chave, suffixes=("_2024", "_2025"), validate="one_to_one")
    if len(j) != len(t24) or len(j) != len(t25):
        raise ValueError(f"{fonte}: recortes não batem entre 2024 e 2025")
    j["dif"] = j.p_2025 - j.p_2024
    j["m_dif"] = np.sqrt(j.m_2024 ** 2 + j.m_2025 ** 2)       # amostras independentes
    j["m_dif_soma"] = j.m_2024 + j.m_2025                     # só para comparação (sobreposição de ICs)
    j["cresceu"] = j.dif.abs() > j.m_dif
    j["cresceu_se_soma"] = j.dif.abs() > j.m_dif_soma
    j.insert(0, "fonte", fonte)
    return j


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_colwidth", 38)
    resultados = []

    print("Reprodução da base por empresa:")
    por_fonte = {"tabelas": {}, "pos_cec": {}}
    for ano in ANOS:
        por_fonte["tabelas"][ano] = aplicar_regras(tabela_publicada(ano, "tabelas"))
        por_fonte["pos_cec"][ano] = aplicar_regras(reproduzir_pos_cec(ano, tabela_publicada(ano, "pos_cec")))

    for fonte, rotulo in (("tabelas", "TABELAS PUBLICADAS (8 mercados)"), ("pos_cec", "BASE POR EMPRESA (6 mercados, n real)")):
        j = comparar_anos(fonte, por_fonte[fonte][2024], por_fonte[fonte][2025])
        resultados.append(j)
        cols = ["recorte", "p_2024", "m_2024", "p_2025", "m_2025", "dif", "m_dif", "cresceu", "cresceu_se_soma"]
        regras = ["passa_margem_2024", "passa_metade_2024", "passa_margem_2025", "passa_metade_2025"]
        if fonte == "pos_cec":
            cols += ["n_2024", "n_2025"]
            regras += ["passa_n_2024", "passa_n_2025"]
        print(f"\n== {rotulo}")
        print(j[cols].round(2).to_string(index=False))
        falhas = j.loc[~j[regras].all(axis=1), "recorte"].tolist()
        print(f"Recortes que falham em alguma regra: {falhas or 'nenhum'}")
        muda = j.loc[j.cresceu != j.cresceu_se_soma, "recorte"].tolist()
        print(f"Recortes cuja conclusão mudaria com a soma das margens: {muda or 'nenhum'}")

    saida = RAIZ / "data" / "processed" / "tic_empresas_h9.csv"
    saida.parent.mkdir(parents=True, exist_ok=True)
    pd.concat(resultados, ignore_index=True).to_csv(saida, index=False, encoding="utf-8")
    print(f"\n[ok] {saida.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
