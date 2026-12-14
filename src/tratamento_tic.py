"""
Tratamento e perfil da TIC Domicílios 2025 (base de indivíduos v1.1)

Pergunta que este script responde:
    A base está limpa, com as variáveis do projeto prontas e rotuladas, e ainda
    reproduz o número oficial depois do tratamento?

Fonte:
    Cetic.br/NIC.br, TIC Domicílios 2025, microdados de indivíduos v1.1 (CC BY 4.0).
    Dados de: 10/12/2026 (ver docs/referencias.md). Entrada gerada por src/coleta_tic.py.

Definições exatas:
    - usuario_internet: C3 == 1 (usou a internet há menos de 3 meses). Universo de TODAS as perguntas.
    - usa_ia: 1 se C13A == 1; 0 se C13A em (0, 97, 98); vazio se C13A == 99 (não perguntado).
      97/98 contam como "não usa" no denominador, como nas tabelas do Cetic.
    - classe_3: A+B, C, DE (a classe A sozinha tem n < 300; ver regra para grupos pequenos).
    - ocupado: PEA em (1, 2, 3) — trabalha, com ou sem remuneração, inclusive afastado.
    - C13B_*_sim / C13C_*_sim: 1 = sim; 0 = não, não sabe ou não respondeu; vazio = não perguntado.

Método, em passos:
    1. Lê só as colunas usadas (vírgula decimal).
    2. Confere a base bruta: linhas, ID único, pesos positivos, réplicas completas.
    3. Cria rótulos a partir do próprio dicionário (sem digitar rótulos à mão) e as variáveis derivadas.
    4. Teste de regressão: a proporção de uso de IA entre usuários tem de dar 32,4990% (tabela M1).
    5. Grava data/processed/tic_individuos.parquet e docs/perfil_dos_dados.md.
       O perfil (público) descreve os maiores pesos de forma agregada; o detalhe por
       entrevistado vai para data/processed/pesos_extremos_detalhe.csv (local, fora do Git).

Premissas e limitações:
    - Nenhuma linha é removida: o universo é um filtro aplicado na análise, não no tratamento.
    - A base não tem estrato nem conglomerado; o desenho amostral entra só pelos 200 pesos de réplica.

Uso:
    python src/tratamento_tic.py
"""

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from estimativas import proporcao, proporcao_por_grupo

RAIZ = Path(__file__).resolve().parents[1]
BRUTO = RAIZ / "data" / "raw" / "tic_domicilios_2025"
CSV = BRUTO / "tic_domicilios_2025_individuos_v1.1.csv"
DICIONARIO = BRUTO / "dicionario_v1.1.xlsx"
SAIDA = RAIZ / "data" / "processed" / "tic_individuos.parquet"
PERFIL = RAIZ / "docs" / "perfil_dos_dados.md"
DETALHE_PESOS = RAIZ / "data" / "processed" / "pesos_extremos_detalhe.csv"  # local, fora do Git

REPS = [f"rep{i}" for i in range(1, 201)]
C13B = ["C13B_A", "C13B_B", "C13B_C", "C13B_OUTRO"]
C13C = ["C13C_A", "C13C_B", "C13C_C", "C13C_D", "C13C_OUTRO"]
# Variáveis categóricas que ganham uma coluna de rótulo (<var>_rot)
CATEGORICAS = ["C3", "C13A", "CLASSE_2015", "GRAU_INST_1", "FAIXA_ETARIA", "SEXO", "AREA",
               "COD_REGIAO_2", "COD_UF", "RACA", "RENDA_FAMILIAR", "PEA", "PEA_2", "TIPO_OCUP", "OCUP_12"]
COLUNAS = ["QUEST", "IDADE", "PESO"] + CATEGORICAS + C13B + C13C + REPS

N_ESPERADO = 24_535
M1_TOTAL_PUBLICADO = 32.4990  # tabela M1, total, "Sim" (%)
M1_MARGEM_PUBLICADA = 2.0741  # tabela M1, total, "Sim" (pontos percentuais)


def br(x: float, casas: int = 0) -> str:
    """Formata número no padrão brasileiro: 1.234,5."""
    s = f"{x:,.{casas}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def tabela_md(cabecalho: list[str], linhas: list[list]) -> str:
    """Tabela em Markdown sem depender de pacotes extras."""
    topo = "| " + " | ".join(cabecalho) + " |\n|" + "---|" * len(cabecalho)
    corpo = "\n".join("| " + " | ".join(str(c) for c in linha) + " |" for linha in linhas)
    return topo + "\n" + corpo


def rotulos_do_dicionario(caminho: Path) -> dict[str, dict[int, str]]:
    """Lê 'código = "rótulo"' de cada variável do dicionário oficial."""
    d = pd.read_excel(caminho, sheet_name="Datamap", header=1)
    d.columns = ["tamanho", "var", "descricao", "tipo", "codigos"]
    mapa = {}
    for _, linha in d.dropna(subset=["codigos"]).iterrows():
        pares = re.findall(r'(\d+)\s*=\s*"([^"]*)"', str(linha["codigos"]))
        if pares:
            mapa[str(linha["var"]).strip()] = {int(k): v.strip() for k, v in pares}
    return mapa


def checar(condicao: bool, mensagem: str, conferencias: list) -> None:
    """Registra a conferência e para o script se ela falhar."""
    conferencias.append(("✅" if condicao else "❌", mensagem))
    if not condicao:
        sys.exit(f"FALHOU: {mensagem}")


def proporcao_ponderada(df: pd.DataFrame, y: str) -> float:
    base = df[df[y].notna()]
    return 100 * (base[y] * base["PESO"]).sum() / base["PESO"].sum()


def main() -> int:
    conferencias: list[tuple[str, str]] = []

    # 1) Leitura
    df = pd.read_csv(CSV, sep=";", decimal=",", usecols=COLUNAS)
    checar(len(df) == N_ESPERADO, f"linhas lidas = {br(len(df))} (esperado {br(N_ESPERADO)})", conferencias)

    # 2) Conferências da base bruta
    checar(df["QUEST"].is_unique, "QUEST é único (um registro por entrevistado)", conferencias)
    checar(bool((df["PESO"] > 0).all()), "todos os pesos são positivos", conferencias)
    checar(bool(df[REPS].notna().all().all()), "as 200 réplicas não têm valores vazios", conferencias)
    checar(bool(df[["PESO"] + CATEGORICAS].notna().all().all()),
           "nenhum vazio no peso e nas variáveis categóricas", conferencias)

    # 3) Rótulos vindos do dicionário
    # As colunas novas são montadas num dicionário e juntadas de uma vez (evita fragmentar a tabela)
    rotulos = rotulos_do_dicionario(DICIONARIO)
    novas = {}
    sem_rotulo = {}
    for var in CATEGORICAS:
        rot = df[var].map(rotulos[var])
        # Caso conhecido: TIPO_OCUP usa 99 no CSV, mas o dicionário diz 4 = "Não se aplica"
        if var == "TIPO_OCUP":
            rot = rot.where(df[var] != 99, "Não se aplica")
        faltam = sorted(df.loc[rot.isna(), var].unique().tolist())
        if faltam:
            sem_rotulo[var] = faltam
        novas[f"{var}_rot"] = rot
    checar(not sem_rotulo, f"todo código tem rótulo no dicionário (TIPO_OCUP = 99 tratado à parte) {sem_rotulo or ''}",
           conferencias)

    # Variáveis derivadas
    novas["usuario_internet"] = df["C3"] == 1
    novas["usa_ia"] = np.select([df["C13A"] == 1, df["C13A"].isin([0, 97, 98])], [1.0, 0.0], default=np.nan)
    novas["classe_3"] = df["CLASSE_2015"].map({1: "A+B", 2: "A+B", 3: "C", 4: "DE"})
    novas["ocupado"] = df["PEA"].isin([1, 2, 3])
    novas["ocupado_rot"] = np.where(novas["ocupado"], "Ocupado", "Não ocupado")
    for col in C13B + C13C:
        novas[f"{col}_sim"] = np.select([df[col] == 1, df[col].isin([0, 97, 98])], [1.0, 0.0], default=np.nan)
    df = pd.concat([df, pd.DataFrame(novas, index=df.index)], axis=1)

    # 4) Teste de regressão contra a tabela M1
    usuarios = df[df["usuario_internet"]]
    checar(bool(usuarios["usa_ia"].notna().all()), "todo usuário de internet respondeu à C13A", conferencias)
    p = proporcao_ponderada(usuarios, "usa_ia")
    checar(abs(p - M1_TOTAL_PUBLICADO) < 0.0001,
           f"uso de IA entre usuários = {br(p, 4)}% (M1 publicada: {br(M1_TOTAL_PUBLICADO, 4)}%)", conferencias)
    e = proporcao(usuarios, "usa_ia")
    checar(abs(e.margem - M1_MARGEM_PUBLICADA) < 0.0001,
           f"margem de erro = {br(e.margem, 4)} (M1 publicada: {br(M1_MARGEM_PUBLICADA, 4)}; fator 1,3009 confirmado pelo Cetic.br)",
           conferencias)

    # 5) Gravação
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    lido = pd.read_parquet(SAIDA)
    checar(lido.shape == df.shape, f"parquet relido com o mesmo formato ({br(lido.shape[0])} × {lido.shape[1]})",
           conferencias)

    escrever_perfil(df, conferencias)
    print("\n".join(f"{s} {m}" for s, m in conferencias))
    print(f"[ok] {SAIDA.relative_to(RAIZ)} e {PERFIL.relative_to(RAIZ)}")
    return 0


def tabela_n(df: pd.DataFrame, var: str, titulo: str) -> str:
    """Por categoria, entre usuários de internet: n, % da população e se o grupo passa na regra.

    A margem é a da estimativa de uso de IA (o número que o grupo mostraria nas telas).
    """
    u = df[df["usuario_internet"]]
    g = u.groupby(var).agg(pop=("PESO", "sum")).reset_index()
    g["pct"] = 100 * g["pop"] / g["pop"].sum()
    est = proporcao_por_grupo(u, "usa_ia", var)
    g = g.merge(est, on=var, how="left", validate="one_to_one")  # 1 linha por grupo dos dois lados
    linhas = []
    for _, r in g.iterrows():
        motivo = [] if r["passa_regra"] else (["n < 300"] if r["n"] < 300 else []) + (["margem > 7,5"] if r["margem"] > 7.5 else [])
        linhas.append([r[var], br(r["n"]), br(r["pct"], 1) + "%", "±" + br(r["margem"], 1),
                       "✅" if r["passa_regra"] else "❌ " + " e ".join(motivo)])
    return f"**{titulo}**\n\n" + tabela_md(["Grupo", "n", "% da população", "Margem (uso de IA)", "Regra"], linhas)


def escrever_perfil(df: pd.DataFrame, conferencias: list) -> None:
    w = df["PESO"]
    n_efetivo = w.sum() ** 2 / (w ** 2).sum()  # tamanho efetivo de Kish
    zeros_rep = 100 * (df[REPS] == 0).to_numpy().mean()
    u = df[df["usuario_internet"]]
    # Maiores pesos: no documento público só a descrição agregada; o detalhe por
    # entrevistado fica num arquivo local em data/processed/ (fora do Git).
    top = df.nlargest(5, "PESO")
    top[["QUEST", "PESO", "IDADE", "SEXO_rot", "COD_UF_rot", "COD_REGIAO_2_rot", "AREA_rot", "CLASSE_2015_rot"]] \
        .to_csv(DETALHE_PESOS, index=False, sep=";", decimal=",", encoding="utf-8")
    regioes = ", ".join(sorted(top["COD_REGIAO_2_rot"].unique()))
    areas = ", ".join(sorted(top["AREA_rot"].unique())).lower()
    descricao_top = (f"Os 5 maiores pesos (de {br(top['PESO'].min())} a {br(top['PESO'].max())} pessoas por entrevistado) "
                     f"são de entrevistados da região {regioes}, área {areas}, com idades entre "
                     f"{int(top['IDADE'].min())} e {int(top['IDADE'].max())} anos. Não foram removidos: pesos altos "
                     "refletem o desenho da amostra (poucas entrevistas para uma população grande), não erro de dado.")
    c13a = u["C13A_rot"].value_counts()

    secoes = [
        "# Perfil dos dados — TIC Domicílios 2025 (indivíduos v1.1)",
        "*Gerado por `src/tratamento_tic.py`. Não editar à mão: rode o script de novo.*",
        "## Conferências do tratamento\n" + "\n".join(f"- {s} {m}" for s, m in conferencias),
        "## Tamanho\n"
        f"- Entrevistados: **{br(len(df))}**; usuários de internet (`C3 = 1`, universo do projeto): **{br(len(u))}**.\n"
        f"- População representada (soma do `PESO`): {br(w.sum() / 1e6, 1)} milhões de pessoas de 10 anos ou mais; "
        f"usuários de internet: {br(u['PESO'].sum() / 1e6, 1)} milhões.\n"
        "- Nenhuma linha removida no tratamento.",
        "## Distribuição do peso amostral\n"
        + tabela_md(["Mínimo", "Mediana", "Média", "Máximo", "Máximo / mediana"],
                    [[br(w.min(), 1), br(w.median(), 1), br(w.mean(), 1), br(w.max()), f"{br(w.max() / w.median())}×"]])
        + f"\n\n- Distribuição muito assimétrica: a média é {br(w.mean() / w.median(), 1)} vezes a mediana.\n"
        f"- **Tamanho efetivo de amostra (Kish):** {br(n_efetivo)} de {br(len(df))} entrevistados "
        f"({br(100 * n_efetivo / len(df))}%). Por causa da variação dos pesos, a amostra vale como uma amostra "
        "aleatória simples desse tamanho — uma das razões de as margens serem maiores do que uma conta ingênua sugeriria.\n"
        f"- Pesos de réplica: {br(zeros_rep, 1)}% dos valores são zero (área fora do sorteio daquela réplica), "
        "como esperado num bootstrap.\n"
        f"- {descricao_top}",
        "## Entrevistados por grupo e regra para grupos pequenos (usuários de internet)\n"
        "Um grupo só aparece sozinho com n ≥ 300 **e** margem ≤ 7,5 pontos. A margem é a da proporção de uso de IA "
        "do grupo (`src/estimativas.py`). \"% da população\" é ponderada pelo `PESO`. "
        "Por causa da variação dos pesos, um n alto não garante margem pequena.",
        tabela_n(df, "classe_3", "Classe (agrupada)"),
        tabela_n(df, "CLASSE_2015_rot", "Classe (original)"),
        tabela_n(df, "GRAU_INST_1_rot", "Grau de instrução"),
        tabela_n(df, "FAIXA_ETARIA_rot", "Faixa etária"),
        tabela_n(df, "SEXO_rot", "Sexo"),
        tabela_n(df, "AREA_rot", "Área"),
        tabela_n(df, "COD_REGIAO_2_rot", "Região"),
        tabela_n(df, "RACA_rot", "Cor ou raça"),
        tabela_n(df, "ocupado_rot", "Ocupado (PEA 1–3)"),
        tabela_n(df, "TIPO_OCUP_rot", "Tipo de ocupação"),
        "## Respostas à C13A (usuários de internet, contagem sem peso)\n"
        + tabela_md(["C13A", "n"], [[k, br(v)] for k, v in c13a.items()]),
        "## Arquivo gerado\n"
        f"`data/processed/tic_individuos.parquet` — {br(df.shape[0])} linhas × {df.shape[1]} colunas: "
        "as colunas originais usadas, os rótulos `*_rot` e as derivadas `usuario_internet`, `usa_ia`, `classe_3`, "
        "`ocupado`, `C13B_*_sim` e `C13C_*_sim`.",
    ]
    PERFIL.write_text("\n\n".join(secoes) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
