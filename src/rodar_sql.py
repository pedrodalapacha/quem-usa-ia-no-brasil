"""
Executa as consultas SQL (DuckDB), confere os resultados e gera excel/conferencia.xlsx

Pergunta que este script responde:
    As tabelas analíticas (marts) estão certas? Elas batem com a função em Python
    e com as tabelas publicadas pelo Cetic.br?

Fonte: data/processed/tic_individuos.parquet (src/tratamento_tic.py) e as tabelas
publicadas em data/raw/tic_domicilios_2025/tabelas/ (src/coleta_tic.py).
Cetic.br/NIC.br, TIC Domicílios 2025, CC BY 4.0. Dados de: 10/12/2026.

Método, em passos:
    1. Roda sql/00_*.sql a sql/05_*.sql, em ordem, numa conexão DuckDB.
    2. Confere: nenhuma junção multiplicou linhas; cada grupo tem 200 réplicas.
    3. Confere a macro SQL contra src/estimativas.py em todos os grupos da pergunta 1.
    4. Compara a conferência (universo do Cetic) com as tabelas M1, M2 e M3 publicadas
       e grava excel/conferencia.xlsx (com fórmulas, para conferir no próprio Excel).

Uso:
    python src/rodar_sql.py
"""

import os
import sys
from pathlib import Path

import duckdb
import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from estimativas import proporcao

RAIZ = Path(__file__).resolve().parents[1]
PASTA_SQL = RAIZ / "sql"
TABELAS = RAIZ / "data" / "raw" / "tic_domicilios_2025" / "tabelas"
EXCEL = RAIZ / "excel" / "conferencia.xlsx"

# Colunas das tabelas publicadas → indicadores do projeto (na ordem em que aparecem)
INDICADORES_PUBLICADOS = {
    "M1": ["usa_ia"],  # só a coluna "Sim"
    "M2": ["C13B_A_sim", "C13B_B_sim", "C13B_C_sim", "C13B_OUTRO_sim"],
    "M3": ["C13C_A_sim", "C13C_B_sim", "C13C_C_sim", "C13C_D_sim", "C13C_OUTRO_sim"],
}
CELULAS_HIFEN: list[str] = []  # células publicadas com "-" (sem número)


def falhar_se(condicao: bool, mensagem: str) -> None:
    print(("❌ " if condicao else "✅ ") + mensagem)
    if condicao:
        sys.exit(f"FALHOU: {mensagem}")


def rodar_sql(con: duckdb.DuckDBPyConnection) -> None:
    for arquivo in sorted(PASTA_SQL.glob("[0-9][0-9]_*.sql")):
        con.execute(arquivo.read_text(encoding="utf-8"))
        print(f"[sql] {arquivo.name}")


def conferir_juncoes(con: duckdb.DuckDBPyConnection) -> None:
    """Explosão de junção: cada visão-base deve ter (pessoas no universo) × (recortes) linhas."""
    n_recortes = con.execute("SELECT count(DISTINCT dimensao) FROM dimensoes").fetchall()[0][0]
    usuarios = con.execute("SELECT count(*) FROM pessoas WHERE usuario_internet").fetchall()[0][0]
    linhas = con.execute("SELECT count(*) FROM base_uso_ia").fetchall()[0][0]
    falhar_se(linhas != usuarios * n_recortes,
              f"base_uso_ia: {linhas} linhas = {usuarios} usuários × {n_recortes} recortes")
    for visao, coluna in [("finalidade_longo", "C13B"), ("motivos_longo", "C13C")]:
        esperado = con.execute(f"""SELECT count(*) FROM (UNPIVOT (SELECT COLUMNS('^{coluna}_.*_sim$')
                               FROM pessoas WHERE usuario_internet) ON COLUMNS(*) INTO NAME i VALUE v)""").fetchall()[0][0]
        obtido = con.execute(f"SELECT count(*) FROM {visao}").fetchall()[0][0]
        falhar_se(obtido != esperado, f"{visao}: {obtido} linhas (respostas válidas esperadas: {esperado})")
    # Barreiras: universo = usuários que disseram "não" à C13A; a divisão tem de ser uma partição
    nao_usuarios = con.execute("SELECT count(*) FROM pessoas WHERE usuario_internet AND C13A = 0").fetchall()[0][0]
    pessoas_barreira = con.execute("SELECT count(*) FROM barreiras_pessoa").fetchall()[0][0]
    falhar_se(pessoas_barreira != nao_usuarios,
              f"barreiras_pessoa: {pessoas_barreira} pessoas = usuários que responderam 'não' à C13A ({nao_usuarios})")
    fora_de_uma = con.execute("""SELECT count(*) FROM barreiras_pessoa
        WHERE div_so_treinaveis + div_mistas + div_so_falta_interesse + div_nenhuma_de_a_b_c <> 1""").fetchall()[0][0]
    falhar_se(fora_de_uma > 0, "divisão sem sobreposição: cada pessoa em exatamente uma categoria")
    soma_ruim = con.execute("""SELECT count(*) FROM (
        SELECT dimensao, grupo, sum(proporcao) AS s FROM barreiras_por_grupo
        WHERE indicador LIKE 'div_%' GROUP BY ALL) WHERE abs(s - 100) > 1e-9""").fetchall()[0][0]
    falhar_se(soma_ruim > 0, "divisão sem sobreposição: as 4 categorias somam 100% em todos os grupos")

    for mart in ["uso_ia_por_grupo", "finalidade_por_grupo", "motivos_por_grupo",
                 "ocupados_uso_ia_por_grupo", "barreiras_por_grupo", "conferencia_cetic"]:
        ruins = con.execute(f"SELECT count(*) FROM {mart} WHERE n_replicas <> 200").fetchall()[0][0]
        total = con.execute(f"SELECT count(*) FROM {mart}").fetchall()[0][0]
        falhar_se(ruins > 0, f"{mart}: {total} grupos, todos com 200 réplicas")
        incompletos = con.execute(f"""SELECT count(*), coalesce(bool_or(passa_regra), false)
                                      FROM {mart} WHERE replicas_validas < 200""").fetchall()[0]
        falhar_se(incompletos[1], f"{mart}: {incompletos[0]} grupo(s) com réplica vazia, nenhum passa na regra")


def conferir_com_python(con: duckdb.DuckDBPyConnection) -> None:
    """A macro SQL e a função Python devem dar o mesmo número em todos os grupos."""
    sql = con.sql("SELECT dimensao, grupo, proporcao, margem FROM uso_ia_por_grupo").df()
    pessoas = con.sql("SELECT * FROM pessoas WHERE usuario_internet").df()
    dims = con.sql("SELECT * FROM dimensoes").df()
    maior_dif = 0.0
    for _, linha in sql.iterrows():
        ids = dims.loc[(dims["dimensao"] == linha["dimensao"]) & (dims["grupo"] == linha["grupo"]), "QUEST"]
        e = proporcao(pessoas[pessoas["QUEST"].isin(ids)], "usa_ia")
        maior_dif = max(maior_dif, abs(e.proporcao - linha["proporcao"]), abs(e.margem - linha["margem"]))
    falhar_se(maior_dif > 1e-9, f"SQL × Python em {len(sql)} grupos: maior diferença = {maior_dif:.1e}")


def ler_publicado(tabela: str) -> pd.DataFrame:
    """Lê proporção e margem publicadas de uma tabela do Cetic (formato longo)."""
    prop = pd.read_excel(next(TABELAS.glob("*proporcao*.xlsx")), sheet_name=tabela, header=None)
    marg = pd.read_excel(next(TABELAS.glob("*margem_de_erro_v*.xlsx")), sheet_name=tabela, header=None)
    linhas = []
    for i in range(4, len(prop)):
        if pd.isna(prop.iloc[i, 0]) or pd.isna(prop.iloc[i, 1]):  # fim da tabela ou linha de rodapé ("Fonte: ...")
            break
        for j, indicador in enumerate(INDICADORES_PUBLICADOS[tabela]):
            # "-" = não resposta ao item (relatório metodológico, p. 55): célula sem número publicado
            if str(prop.iloc[i, 2 + j]).strip() == "-":
                CELULAS_HIFEN.append(f"{tabela} {prop.iloc[i, 0]} / {prop.iloc[i, 1]} / {indicador}")
                continue
            linhas.append({"tabela": tabela, "dimensao": str(prop.iloc[i, 0]).strip(),
                           "grupo": str(prop.iloc[i, 1]).strip(), "indicador": indicador,
                           "publicado": float(prop.iloc[i, 2 + j]), "margem_publicada": float(marg.iloc[i, 2 + j])})
    return pd.DataFrame(linhas)


def situacao(dif_p: float, dif_m: float) -> str:
    if abs(dif_p) < 1e-4 and abs(dif_m) < 1e-4:
        return "idêntico"
    if abs(dif_p) < 0.01 and abs(dif_m) < 0.01:
        return "arredondamento"
    return "divergente"


def gerar_excel(con: duckdb.DuckDBPyConnection) -> None:
    publicado = pd.concat([ler_publicado(t) for t in INDICADORES_PUBLICADOS], ignore_index=True)
    calculado = con.sql("SELECT tabela, dimensao, grupo, indicador, proporcao, margem FROM conferencia_cetic").df()
    comp = publicado.merge(calculado, on=["tabela", "dimensao", "grupo", "indicador"], how="left",
                           validate="one_to_one")
    sem_par = comp[comp["proporcao"].isna()]
    comp = comp[comp["proporcao"].notna()].copy()
    comp["situacao"] = [situacao(a - b, c - d) for a, b, c, d in
                        zip(comp["proporcao"], comp["publicado"], comp["margem"], comp["margem_publicada"])]

    print(f"[conferência] {len(comp)} células comparadas; "
          + ", ".join(f"{k}: {v}" for k, v in comp["situacao"].value_counts().items()))
    recortes_sem_par = sorted(sem_par["dimensao"].unique())
    print(f"[conferência] sem recorte equivalente no projeto: {recortes_sem_par} ({len(sem_par)} células)")
    print(f"[conferência] células publicadas com '-' (sem número): {len(CELULAS_HIFEN)} {CELULAS_HIFEN}")
    for _, r in comp[comp["situacao"] != "idêntico"].iterrows():
        print(f"   {r['situacao']}: {r['tabela']} {r['dimensao']} / {r['grupo']} / {r['indicador']}: "
              f"{r['proporcao']:.4f} × {r['publicado']:.4f} | margem {r['margem']:.4f} × {r['margem_publicada']:.4f}")
    falhar_se((comp["situacao"] == "divergente").any(), "nenhuma célula divergente das tabelas publicadas")

    wb = Workbook()
    leia = wb.active
    leia.title = "Leia-me"
    for linha in [
        ["Conferência: TIC Domicílios 2025 — números do projeto × tabelas publicadas pelo Cetic.br"],
        ["Gerado por src/rodar_sql.py a partir de data/marts/conferencia_cetic.parquet."],
        ["Fonte: Cetic.br/NIC.br, TIC Domicílios 2025, microdados de indivíduos v1.1 e tabelas v1.0 (CC BY 4.0). Dados de: 10/12/2026."],
        ["Universos: M1 = usuários de internet (C3 = 1); M2 = C13A = 1 e M3 = C13A = 0, sem filtrar C3 (como o Cetic)."],
        ["Margens: 1,96 × raiz(1,3009 × soma(réplica − média das réplicas)² / 199). Fator 1,3009 confirmado pelo Cetic.br."],
        ["Situação: idêntico (|diferença| < 0,0001), arredondamento (< 0,01) ou divergente. As colunas de diferença e situação são fórmulas."],
        [f"Recortes publicados sem equivalente no projeto (não conferidos): {', '.join(recortes_sem_par)}."],
        [f"Células publicadas com '-' (não resposta ao item; sem número para conferir): {len(CELULAS_HIFEN)}."],
    ]:
        leia.append(linha)
    leia["A1"].font = Font(bold=True, size=13)
    leia.column_dimensions["A"].width = 130

    ws = wb.create_sheet("Conferência")
    cab = ["Tabela", "Recorte", "Grupo", "Indicador", "Publicado (%)", "Calculado (%)", "Diferença",
           "Margem publicada", "Margem calculada", "Diferença margem", "Situação"]
    ws.append(cab)
    for i, r in enumerate(comp.itertuples(index=False), start=2):
        ws.append([r.tabela, r.dimensao, r.grupo, r.indicador, r.publicado, r.proporcao, f"=F{i}-E{i}",
                   r.margem_publicada, r.margem, f"=I{i}-H{i}",
                   f'=IF(AND(ABS(G{i})<0.0001,ABS(J{i})<0.0001),"idêntico",'
                   f'IF(AND(ABS(G{i})<0.01,ABS(J{i})<0.01),"arredondamento","divergente"))'])
    ultima = ws.max_row
    for col in "EFGHIJ":
        for c in ws[f"{col}2:{col}{ultima}"]:
            c[0].number_format = "0.0000"
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="5B7A99")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:K{ultima}"
    for j, largura in enumerate([8, 24, 30, 16, 14, 14, 11, 16, 16, 16, 15], start=1):
        ws.column_dimensions[get_column_letter(j)].width = largura
    ws.conditional_formatting.add(f"K2:K{ultima}", CellIsRule(operator="equal", formula=['"divergente"'],
                                                              fill=PatternFill("solid", fgColor="F9D2B6")))

    resumo = wb.create_sheet("Resumo")
    resumo.append(["Situação", "Células"])
    for s in ["idêntico", "arredondamento", "divergente"]:
        resumo.append([s, f'=COUNTIF(Conferência!K:K,"{s}")'])
    resumo.append(["Total", "=SUM(B2:B4)"])
    resumo["A1"].font = resumo["B1"].font = Font(bold=True)

    EXCEL.parent.mkdir(exist_ok=True)
    wb.save(EXCEL)
    print(f"[ok] {EXCEL.relative_to(RAIZ)}")


def main() -> int:
    os.chdir(RAIZ)  # os caminhos dentro dos .sql são relativos à raiz do projeto
    (RAIZ / "data" / "marts").mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    rodar_sql(con)
    conferir_juncoes(con)
    conferir_com_python(con)
    gerar_excel(con)
    return 0


if __name__ == "__main__":
    sys.exit(main())
