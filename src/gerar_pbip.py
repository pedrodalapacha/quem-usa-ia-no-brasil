"""Gera o modelo semântico (TMDL) e o relatório (PBIR) do painel, a partir das prévias aprovadas.
Rodar da raiz do projeto. Escreve só dentro de powerbi/power-bi-quem-usa-ia-no-brasil.*"""
import json
import shutil
from pathlib import Path

BASE = Path("powerbi")
NOME = "power-bi-quem-usa-ia-no-brasil"
SM = BASE / f"{NOME}.SemanticModel" / "definition"
RP = BASE / f"{NOME}.Report"
DEF = RP / "definition"

TINTA, TINTA2, FILETE, PLANO = "#1E1E2E", "#5F5A78", "#E4E2EE", "#F6F5FB"
DESTAQUE, NEBLINA = "#6C4CF0", "#A8A3BE"
# fontes no formato que o Power BI grava, com a lista de reserva (sem ela o cartão cai numa fonte serifada)
FONTE_TEXTO = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
FONTE_NUMERO = "'''Segoe UI Bold'', wf_segoe-ui_bold, helvetica, arial, sans-serif'"
PASTA_PADRAO = r"C:\quem-usa-ia-no-brasil\data\marts" + "\\"  # exemplo neutro; cada um ajusta o parâmetro

# =====================================================================
# MODELO SEMÂNTICO (TMDL)
# =====================================================================
def q(s):
    return f"'{s}'" if any(ch in s for ch in " %()×-") else s


def tmdl_tabela(nome, colunas, m, medidas=(), oculta=False):
    """colunas: (nome, tipo, sortBy|None, oculta). m: código M (linhas)."""
    out = [f"table {q(nome)}"]
    if oculta:
        out.append("\tisHidden")
    out.append("")
    for med in medidas:
        mnome, expr, fmt = med[:3]
        out.append(f"\tmeasure {q(mnome)} = {expr}")
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        if len(med) > 3:  # formato dinâmico (expressão DAX que devolve o formato)
            out.append(f"\t\tformatStringDefinition = {med[3]}")
        out.append("")
    for (c, tipo, sort, esc) in colunas:
        out.append(f"\tcolumn {q(c)}")
        out.append(f"\t\tdataType: {tipo}")
        if esc:
            out.append("\t\tisHidden")
        out.append("\t\tsummarizeBy: none")
        out.append(f"\t\tsourceColumn: {c}")
        if sort:
            out.append(f"\t\tsortByColumn: {sort}")
        out.append("")
    out.append(f"\tpartition {q(nome)} = m")
    out.append("\t\tmode: import")
    out.append("\t\tsource =")
    out += ["\t\t\t\t" + linha for linha in m]
    out.append("")
    return "\n".join(out) + "\n"


T, I, D, B = "string", "int64", "double", "boolean"

# aceita PastaDados com ou sem a barra final
PASTA = '    Pasta = if Text.EndsWith(PastaDados, "\\") then PastaDados else PastaDados & "\\",'

uso_cols = [("segmento", T, None, False), ("dimensao", T, None, False), ("grupo", T, None, False),
            ("rotulo", T, "ordem", False), ("ordem", I, None, True), ("n", I, None, False),
            ("proporcao", D, None, False), ("margem", D, None, False), ("passa_regra", B, None, False)]
uso_m = [
    "let",
    PASTA,
    '    Geral = Parquet.Document(File.Contents(Pasta & "uso_ia_por_grupo.parquet")),',
    '    Todos = Table.AddColumn(Geral, "segmento", each "Todos", type text),',
    "    // o mart de ocupados não tem linha TOTAL: ela é a linha OCUPAÇÃO = Ocupado do mart geral",
    '    TotOcup = Table.TransformColumns(Table.SelectRows(Geral, each [dimensao] = "OCUPAÇÃO" and [grupo] = "Ocupado"), {{"dimensao", each "TOTAL"}, {"grupo", each "Total"}}),',
    '    Ocup = Table.AddColumn(Table.Combine({Parquet.Document(File.Contents(Pasta & "ocupados_uso_ia_por_grupo.parquet")), TotOcup}), "segmento", each "Ocupados", type text),',
    "    Uniao = Table.Combine({Todos, Ocup}),",
    "    // rótulos curtos só para os grupos mostrados na tela 2 (o resto fica nulo e some do gráfico)",
    '    Mapa = [#"Superior" = {"Superior", 1}, #"Médio" = {"Médio", 2}, #"Fundamental" = {"Fundamental", 3},',
    '            #"De 16 a 24 anos" = {"16 a 24 anos", 11}, #"De 25 a 34 anos" = {"25 a 34", 12}, #"De 35 a 44 anos" = {"35 a 44", 13},',
    '            #"De 45 a 59 anos" = {"45 a 59", 14}, #"De 60 anos ou mais" = {"60 ou mais", 15},',
    '            #"A+B" = {"A+B", 21}, #"C" = {"C", 22}, #"DE" = {"DE", 23}],',
    '    Valido = (d, g) => List.Contains({"GRAU DE INSTRUÇÃO", "FAIXA ETÁRIA", "CLASSE (A+B, C, DE)"}, d) and Record.HasFields(Mapa, g),',
    '    ComRotulo = Table.AddColumn(Uniao, "rotulo", each if Valido([dimensao], [grupo]) then Record.Field(Mapa, [grupo]){0} else null, type text),',
    '    ComOrdem = Table.AddColumn(ComRotulo, "ordem", each if [rotulo] <> null then Record.Field(Mapa, [grupo]){1} else 99, Int64.Type),',
    '    Sel = Table.SelectColumns(ComOrdem, {"segmento", "dimensao", "grupo", "rotulo", "ordem", "n", "proporcao", "margem", "passa_regra"}),',
    '    Tipos = Table.TransformColumnTypes(Sel, {{"dimensao", type text}, {"grupo", type text}, {"n", Int64.Type}, {"proporcao", type number}, {"margem", type number}, {"passa_regra", type logical}})',
    "in",
    "    Tipos",
]

bar_cols = [("segmento", T, None, False), ("indicador", T, None, False), ("dimensao", T, None, False),
            ("grupo", T, None, False), ("categoria", T, "ordem_categoria", False), ("ordem_categoria", I, None, True),
            ("definicao", T, None, False), ("n", I, None, False), ("proporcao", D, None, False),
            ("margem", D, None, False), ("passa_regra", B, None, False),
            ("faixa", T, "ordem_faixa", False), ("ordem_faixa", I, None, True)]
bar_m = [
    "let",
    PASTA,
    '    Fonte = Parquet.Document(File.Contents(Pasta & "barreiras_por_grupo.parquet")),',
    "    // segmento do segmentador da tela 4; linhas de outros recortes (idade etc.) ficam sem segmento",
    '    Seg = Table.AddColumn(Fonte, "segmento", each if [dimensao] = "TOTAL" then "Todos"',
    '        else if [dimensao] = "OCUPAÇÃO" and [grupo] = "Ocupado" then "Ocupados"',
    '        else if [dimensao] = "TIPO DE OCUPAÇÃO" and [grupo] = "Formal" then "Formais"',
    '        else if [dimensao] = "TIPO DE OCUPAÇÃO" and [grupo] = "Informal" then "Informais" else null, type text),',
    '    Cats = [div_so_treinaveis = {"Só barreiras treináveis", 1, "Citaram não conhecer ou não saber usar, e não citaram falta de interesse."},',
    '            div_mistas = {"Treináveis e falta de interesse", 2, "Citaram não conhecer ou não saber usar, e também falta de interesse."},',
    '            div_so_falta_interesse = {"Só falta de interesse", 3, "Citaram falta de interesse ou necessidade, sem barreira treinável."},',
    '            div_nenhuma_de_a_b_c = {"Só privacidade ou outro motivo", 4, "Não citaram falta de interesse, desconhecimento nem falta de habilidade. A grande maioria citou privacidade; inclui 18 entrevistados (0,1%) que não citaram nenhum motivo."}],',
    '    C1 = Table.AddColumn(Seg, "categoria", each if Record.HasFields(Cats, [indicador]) then Record.Field(Cats, [indicador]){0} else null, type text),',
    '    C2 = Table.AddColumn(C1, "ordem_categoria", each if [categoria] <> null then Record.Field(Cats, [indicador]){1} else 99, Int64.Type),',
    '    C3 = Table.AddColumn(C2, "definicao", each if [categoria] <> null then Record.Field(Cats, [indicador]){2} else null, type text),',
    "    // faixa curta só para 16 anos ou mais (o público do RH é adulto; 10 a 15 fica de fora da dica por idade)",
    '    Faixas = [#"De 16 a 24 anos" = {"16 a 24", 1}, #"De 25 a 34 anos" = {"25 a 34", 2}, #"De 35 a 44 anos" = {"35 a 44", 3},',
    '              #"De 45 a 59 anos" = {"45 a 59", 4}, #"De 60 anos ou mais" = {"60 ou mais", 5}],',
    "    // faixas em que alguma barra da dica não passa na regra ganham \" *\" (explicado na nota da dica)",
    '    Falha = List.Distinct(Table.SelectRows(C3, each [dimensao] = "FAIXA ETÁRIA" and List.Contains({"div_so_treinaveis", "div_so_falta_interesse"}, [indicador]) and [passa_regra] <> true)[grupo]),',
    '    C4 = Table.AddColumn(C3, "faixa", each if [dimensao] = "FAIXA ETÁRIA" and Record.HasFields(Faixas, [grupo]) then Record.Field(Faixas, [grupo]){0} & (if List.Contains(Falha, [grupo]) then " *" else "") else null, type text),',
    '    C5 = Table.AddColumn(C4, "ordem_faixa", each if [faixa] <> null then Record.Field(Faixas, [grupo]){1} else 99, Int64.Type),',
    '    Sel = Table.SelectColumns(C5, {"segmento", "indicador", "dimensao", "grupo", "categoria", "ordem_categoria", "definicao", "n", "proporcao", "margem", "passa_regra", "faixa", "ordem_faixa"}),',
    '    Tipos = Table.TransformColumnTypes(Sel, {{"indicador", type text}, {"dimensao", type text}, {"grupo", type text}, {"n", Int64.Type}, {"proporcao", type number}, {"margem", type number}, {"passa_regra", type logical}})',
    "in",
    "    Tipos",
]

ef_cols = [("efeito", T, None, False), ("rotulo", T, None, False), ("destaque", B, None, False),
           ("efeito_pp", D, None, False), ("margem_pp", D, None, False), ("ic_inf", D, None, False),
           ("ic_sup", D, None, False), ("p_holm", D, None, False), ("significativo_holm", B, None, False)]
ef_m = [
    "let",
    PASTA,
    '    Fonte = Parquet.Document(File.Contents(Pasta & "efeitos_marginais.parquet")),',
    "    // modelo pós-hoc de 16 anos ou mais (base das recomendações)",
    '    So16 = Table.SelectRows(Fonte, each Text.StartsWith([modelo], "16 anos")),',
    '    Nomes = [#"Escolaridade: Superior vs Médio" = "Superior × médio", #"Faixa etária: 16 a 24 vs 25 a 34" = "16 a 24 anos × 25 a 34",',
    '             #"Classe: DE vs C" = "Classe DE × C", #"Escolaridade: Até fundamental vs Médio" = "Até fundamental × médio",',
    '             #"Faixa etária: 35 a 44 vs 25 a 34" = "35 a 44 anos × 25 a 34", #"Faixa etária: 45 a 59 vs 25 a 34" = "45 a 59 anos × 25 a 34",',
    '             #"Faixa etária: 60 ou mais vs 25 a 34" = "60 anos ou mais × 25 a 34"],',
    "    // só os efeitos conclusivos (significativos após Holm) ganham rótulo e aparecem no gráfico",
    '    R = Table.AddColumn(So16, "rotulo", each if [significativo_holm] and Record.HasFields(Nomes, [efeito]) then Record.Field(Nomes, [efeito]) else null, type text),',
    '    Dq = Table.AddColumn(R, "destaque", each List.Contains({"Escolaridade: Superior vs Médio", "Faixa etária: 60 ou mais vs 25 a 34"}, [efeito]), type logical),',
    '    Sel = Table.SelectColumns(Dq, {"efeito", "rotulo", "destaque", "efeito_pp", "margem_pp", "ic_inf", "ic_sup", "p_holm", "significativo_holm"}),',
    '    Tipos = Table.TransformColumnTypes(Sel, {{"efeito", type text}, {"efeito_pp", type number}, {"margem_pp", type number}, {"ic_inf", type number}, {"ic_sup", type number}, {"p_holm", type number}, {"significativo_holm", type logical}})',
    "in",
    "    Tipos",
]


def seg_m(lista):
    linhas = ", ".join(f'{{"{s}", {i + 1}}}' for i, s in enumerate(lista))
    return ["let", f"    Fonte = #table(type table [segmento = text, ordem = Int64.Type], {{{linhas}}})", "in", "    Fonte"]


seg_cols = [("segmento", T, "ordem", False), ("ordem", I, None, True)]

P = '0.0"%"'
MEDIDAS = [
    # segmentadores (desconectados: as medidas leem a seleção; sem seleção = Todos)
    ("Seg", 'SELECTEDVALUE(Segmento[segmento], "Todos")', None),
    ("Seg T2", "SELECTEDVALUE('Segmento T2'[segmento], \"Todos\")", None),
    # ---------- tela 2
    ("Uso %", "VAR s = [Seg T2] VAR r = SELECTEDVALUE(Uso[rotulo]) RETURN IF(NOT ISBLANK(r), CALCULATE(MAX(Uso[proporcao]), Uso[segmento] = s, Uso[passa_regra] = TRUE()))", P),
    ("Uso margem", "VAR s = [Seg T2] VAR r = SELECTEDVALUE(Uso[rotulo]) RETURN IF(NOT ISBLANK(r), CALCULATE(MAX(Uso[margem]), Uso[segmento] = s))", '"±"0.0'),
    ("Uso escolaridade %", 'CALCULATE([Uso %], Uso[dimensao] = "GRAU DE INSTRUÇÃO")', P),
    ("Uso idade %", 'CALCULATE([Uso %], Uso[dimensao] = "FAIXA ETÁRIA")', P),
    ("Uso classe %", 'CALCULATE([Uso %], Uso[dimensao] = "CLASSE (A+B, C, DE)")', P),
    ("Cor barra T2", 'IF(SELECTEDVALUE(Uso[rotulo]) = "Superior", "#6C4CF0", "#A8A3BE")', None),
]
for nome, dim, grupo in [("T2 superior", "GRAU DE INSTRUÇÃO", "Superior"), ("T2 fundamental", "GRAU DE INSTRUÇÃO", "Fundamental"),
                         ("T2 AB", "CLASSE (A+B, C, DE)", "A+B"), ("T2 DE", "CLASSE (A+B, C, DE)", "DE"),
                         ("T2 16 a 24", "FAIXA ETÁRIA", "De 16 a 24 anos"), ("T2 60 mais", "FAIXA ETÁRIA", "De 60 anos ou mais")]:
    MEDIDAS.append((nome, f'VAR s = [Seg T2] RETURN CALCULATE(MAX(Uso[proporcao]), REMOVEFILTERS(Uso), Uso[segmento] = s, Uso[dimensao] = "{dim}", Uso[grupo] = "{grupo}")', P))
MEDIDAS += [
    ("T2 n", 'VAR s = [Seg T2] RETURN CALCULATE(MAX(Uso[n]), REMOVEFILTERS(Uso), Uso[segmento] = s, Uso[dimensao] = "TOTAL")', "#,0"),
    # textos dinâmicos: nenhum quebra com valor vazio; sem dado, mostram um texto neutro
    ("T2 diferença", 'VAR a = [T2 superior] VAR b = [T2 fundamental] RETURN IF(ISBLANK(a) || ISBLANK(b), "—", "+" & FORMAT(ROUND(a - b, 0), "0") & " pontos")', None),
    ("T2 texto diferença", 'VAR a = [T2 superior] VAR b = [T2 fundamental] RETURN IF(ISBLANK(a) || ISBLANK(b), "Diferença entre curso superior e fundamental, sem ajuste (a tela 3 ajusta).", FORMAT(a, "0.0") & "% com curso superior usaram IA, contra " & FORMAT(b, "0.0") & "% com fundamental. Diferença sem ajuste (a tela 3 ajusta).")', None),
    ("T2 título 2", 'VAR a = [T2 superior] VAR b = [T2 fundamental] RETURN IF(ISBLANK(a) || ISBLANK(b), "Compare os grupos no gráfico ao lado.", "Com curso superior, " & FORMAT(a, "0") & "%; com fundamental, " & FORMAT(b, "0") & "%.")', None),
    ("T2 fato classe", 'VAR a = [T2 AB] VAR b = [T2 DE] RETURN IF(ISBLANK(a) || ISBLANK(b), "—", FORMAT(a, "0") & "% × " & FORMAT(b, "0") & "%")', None),
    ("T2 fato idade", 'VAR a = [T2 16 a 24] VAR b = [T2 60 mais] RETURN IF(ISBLANK(a) || ISBLANK(b), "—", FORMAT(a, "0") & "% × " & FORMAT(b, "0") & "%")', None),
    ("T2 subtítulo", 'VAR n = [T2 n] RETURN IF([Seg T2] = "Ocupados", "Usuários de internet ocupados", "Usuários de internet") & " que usaram IA nos últimos 3 meses, Brasil, 2025" & IF(ISBLANK(n), ".", " (n = " & FORMAT(n, "#,0") & ").")', None),
    # ---------- tela 3
    ("Efeito", "VAR r = SELECTEDVALUE(Efeitos[rotulo]) RETURN IF(NOT ISBLANK(r), MAX(Efeitos[efeito_pp]))", '+0.0;-0.0;0.0'),
    ("IC inferior", "IF(NOT ISBLANK(SELECTEDVALUE(Efeitos[rotulo])), MAX(Efeitos[ic_inf]))", '+0.0;-0.0;0.0'),
    ("IC superior", "IF(NOT ISBLANK(SELECTEDVALUE(Efeitos[rotulo])), MAX(Efeitos[ic_sup]))", '+0.0;-0.0;0.0'),
    ("Cor efeito", 'IF(MAXX(Efeitos, INT(Efeitos[destaque])) = 1, "#6C4CF0", "#A8A3BE")', None),
]
for nome, ind in [("T4 só treináveis", "div_so_treinaveis"), ("T4 alguma treinável", "tem_barreira_treinavel"), ("T4 privacidade", "privacidade")]:
    MEDIDAS.append((nome, f'VAR s = [Seg] RETURN CALCULATE(MAX(Barreiras[proporcao]), REMOVEFILTERS(Barreiras), Barreiras[segmento] = s, Barreiras[indicador] = "{ind}")', P))
MEDIDAS += [
    # fatos da tela 4 como texto: no cartão, FORMAT saiu com ponto decimal (o visual consulta com outra
    # configuração regional); SUBSTITUTE garante a vírgula em qualquer configuração
    ("T4 alguma texto",'VAR v = [T4 alguma treinável] RETURN IF(ISBLANK(v), "—", SUBSTITUTE(FORMAT(v, "0.0"), ".", ",") & "%")', None),
    ("T4 privacidade texto", 'VAR v = [T4 privacidade] RETURN IF(ISBLANK(v), "—", SUBSTITUTE(FORMAT(v, "0.0"), ".", ",") & "%")', None),
    ("T4 n", 'VAR s = [Seg] RETURN CALCULATE(MAX(Barreiras[n]), REMOVEFILTERS(Barreiras), Barreiras[segmento] = s, Barreiras[indicador] = "div_so_treinaveis")', "#,0"),
    ("Barreira %", "VAR s = [Seg] VAR c = SELECTEDVALUE(Barreiras[categoria]) RETURN IF(NOT ISBLANK(c), CALCULATE(MAX(Barreiras[proporcao]), Barreiras[segmento] = s))", P),
    ("Barreira margem", "VAR s = [Seg] VAR c = SELECTEDVALUE(Barreiras[categoria]) RETURN IF(NOT ISBLANK(c), CALCULATE(MAX(Barreiras[margem]), Barreiras[segmento] = s))", '"±"0.0'),
    ("Barreira definição", "SELECTEDVALUE(Barreiras[definicao])", None),
    ("Cor barra T4", 'IF(SELECTEDVALUE(Barreiras[categoria]) = "Só barreiras treináveis", "#6C4CF0", "#A8A3BE")', None),
    ("T4 título 1", 'VAR p = DIVIDE([T4 alguma treinável], 100) RETURN IF(ISBLANK(p), "Muitos citam uma barreira que um treinamento resolve.", SWITCH(TRUE(), p >= 0.685, "Sete em cada dez", p >= 0.633, "Dois em cada três", "Três em cada cinco") & " citam uma barreira que um treinamento resolve.")', None),
    ("T4 um em cada", 'VAR k = DIVIDE(100, [T4 só treináveis]) RETURN IF(ISBLANK(k), BLANK(), FORMAT(ROUND(k, 0), "0"))', None),
    ("T4 título 2", 'VAR k = [T4 um em cada] RETURN IF(ISBLANK(k), "Mas poucos têm apenas essas barreiras.", "Mas só 1 em cada " & k & " tem apenas essas barreiras.")', None),
    ("T4 rodapé", 'VAR k = [T4 um em cada] RETURN IF(ISBLANK(k), "Se treinamento sozinho não alcança todos, o que o RH deve fazer?", "Se treinamento sozinho alcança só 1 em cada " & k & ", o que o RH deve fazer?")', None),
    ("T4 subtítulo", 'VAR s = [Seg] VAR n = [T4 n] RETURN "Usuários de internet" & SWITCH(s, "Ocupados", " ocupados", "Formais", " ocupados formais", "Informais", " ocupados informais", "") & " que não usaram IA nos últimos 3 meses, Brasil, 2025" & IF(ISBLANK(n), "", " (n = " & FORMAT(n, "#,0") & ")") & ". Motivos de múltipla escolha: os números dizem quantos citaram."', None),
    # fato da recomendação 1: todos que não usam, não muda com o segmentador
    ("T4 fato idade", 'VAR a = CALCULATE(MAX(Barreiras[proporcao]), REMOVEFILTERS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[grupo] = "De 60 anos ou mais", Barreiras[indicador] = "div_so_treinaveis") VAR b = CALCULATE(MAX(Barreiras[proporcao]), REMOVEFILTERS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[grupo] = "De 25 a 34 anos", Barreiras[indicador] = "div_so_treinaveis") RETURN IF(ISBLANK(a) || ISBLANK(b), "—", FORMAT(a, "0") & "% × " & FORMAT(b, "0") & "%")', None),
    # dica por idade: fora da regra devolve 0 e o formato dinâmico escreve "amostra insuficiente" no lugar da barra
    ("Só barreiras treináveis", 'VAR f = SELECTEDVALUE(Barreiras[faixa]) VAR v = CALCULATE(MAX(Barreiras[proporcao]), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_treinaveis") VAR ok = CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_treinaveis", Barreiras[passa_regra] = TRUE()) > 0 RETURN IF(ISBLANK(f) || ISBLANK(v), BLANK(), IF(ok, v, 0))', None, 'IF(CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_treinaveis", Barreiras[passa_regra] = TRUE()) > 0, "0.0""%""", """amostra insuficiente""")'),
    ("Só falta de interesse", 'VAR f = SELECTEDVALUE(Barreiras[faixa]) VAR v = CALCULATE(MAX(Barreiras[proporcao]), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_falta_interesse") VAR ok = CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_falta_interesse", Barreiras[passa_regra] = TRUE()) > 0 RETURN IF(ISBLANK(f) || ISBLANK(v), BLANK(), IF(ok, v, 0))', None, 'IF(CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_falta_interesse", Barreiras[passa_regra] = TRUE()) > 0, "0.0""%""", """amostra insuficiente""")'),
]

SM.joinpath("tables").mkdir(parents=True, exist_ok=True)
for f in SM.joinpath("tables").glob("*.tmdl"):
    f.unlink()
tabelas = {
    "Uso": tmdl_tabela("Uso", uso_cols, uso_m),
    "Barreiras": tmdl_tabela("Barreiras", bar_cols, bar_m),
    "Efeitos": tmdl_tabela("Efeitos", ef_cols, ef_m),
    "Segmento": tmdl_tabela("Segmento", seg_cols, seg_m(["Todos", "Ocupados", "Formais", "Informais"])),
    "Segmento T2": tmdl_tabela("Segmento T2", seg_cols, seg_m(["Todos", "Ocupados"])),
    "Medidas": tmdl_tabela("Medidas", [("x", T, None, True)],
                           ["let", "    Fonte = #table(type table [x = text], {})", "in", "    Fonte"], MEDIDAS),
}
for nome, txt in tabelas.items():
    SM.joinpath("tables", f"{nome}.tmdl").write_text(txt, encoding="utf-8")

# o parâmetro só é criado se ainda não existir: depois de ajustado no Desktop, guarda o caminho
# local de cada um (protegido com git update-index --skip-worktree) e nunca é sobrescrito aqui
if not SM.joinpath("expressions.tmdl").exists():
    SM.joinpath("expressions.tmdl").write_text(
        f'expression PastaDados = "{PASTA_PADRAO}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
        "\tannotation PBI_ResultType = Text\n", encoding="utf-8")

ordem = ["PastaDados"] + list(tabelas)
SM.joinpath("model.tmdl").write_text(
    "model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: pt-BR\n"
    "\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
    "annotation __PBI_TimeIntelligenceEnabled = 0\n\n"
    f"annotation PBI_QueryOrder = {json.dumps(ordem, ensure_ascii=False)}\n\n"
    'annotation PBI_ProTooling = ["DevMode"]\n\n'
    + "".join(f"ref table {q(t)}\n" for t in tabelas)
    + "\nref cultureInfo pt-BR\n\n", encoding="utf-8")

# =====================================================================
# RELATÓRIO (PBIR)
# =====================================================================
def L(v):
    return {"expr": {"Literal": {"Value": v}}}


def cor(h):
    return {"solid": {"color": L(f"'{h}'")}}


def medida(nome, ent="Medidas"):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": nome}}


def coluna(ent, nome):
    return {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": nome}}


def proj(campo):
    p = campo.get("Measure") or campo.get("Column")
    ref = f'{p["Expression"]["SourceRef"]["Entity"]}.{p["Property"]}'
    return {"field": campo, "queryRef": ref, "nativeQueryRef": p["Property"]}


SEM_FUNDO = {"background": [{"properties": {"show": L("false")}}], "border": [{"properties": {"show": L("false")}}],
             "dropShadow": [{"properties": {"show": L("false")}}], "title": [{"properties": {"show": L("false")}}]}

paginas = {}  # id -> lista de visuais


def add(pagina, nome, x, y, w, h, visual, extra_container=None):
    lista = paginas.setdefault(pagina, [])
    vco = dict(SEM_FUNDO)
    if extra_container:
        vco.update(extra_container)
    visual["visualContainerObjects"] = vco
    lista.append({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json",
                  "name": nome, "position": {"x": x, "y": y, "z": len(lista) * 100, "width": w, "height": h, "tabOrder": len(lista) * 100},
                  "visual": visual})


def texto(pagina, nome, x, y, w, h, runs, alinhar="left"):
    """runs: lista de (texto, tamanho_pt, cor, negrito) num parágrafo; use None para quebrar parágrafo."""
    pars, atual = [], []
    for r in runs + [None]:
        if r is None:
            if atual:
                pars.append({"textRuns": atual, "horizontalTextAlignment": alinhar})
            atual = []
            continue
        t, tam, c, neg = r
        estilo = {"fontFamily": "Segoe UI", "fontSize": f"{tam}pt", "color": c}
        if neg:
            estilo["fontWeight"] = "bold"
        atual.append({"value": t, "textStyle": estilo})
    maior = max(r[1] for r in runs if r is not None)
    h = max(h, int(16 + maior * 1.58) + 2)  # evita barra de rolagem (aviso do validador)
    add(pagina, nome, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": pars}}]}})


def titulo_dinamico(pagina, nome, x, y, w, h, nome_medida, tam, c, neg=True):
    """Texto ligado a uma medida: forma sem preenchimento com o título vindo da medida."""
    add(pagina, nome, x, y, w, h,
        {"visualType": "shape", "objects": {"fill": [{"properties": {"show": L("false")}}],
                                            "outline": [{"properties": {"show": L("false")}}]}},
        {"title": [{"properties": {"show": L("true"), "text": {"expr": medida(nome_medida)}, "fontColor": cor(c),
                                   "fontSize": L(f"{tam}D"), "bold": L("true" if neg else "false"),
                                   "alignment": L("'left'"), "titleWrap": L("true"), "fontFamily": L(FONTE_TEXTO)}}]})


def filete(pagina, nome, x, y, w, h=2):
    add(pagina, nome, x, y, w, h,
        {"visualType": "shape", "objects": {"fill": [{"properties": {"show": L("true"), "fillColor": cor(FILETE), "transparency": L("0D")}}],
                                            "outline": [{"properties": {"show": L("false")}}]}})


def cartao(pagina, nome, x, y, w, h, nome_medida, tam, c, dica_pagina=None):
    extra = None
    if dica_pagina:
        extra = {"visualTooltip": [{"properties": {"show": L("true"), "type": L("'Canvas'"), "section": L(f"'{dica_pagina}'")}}]}
    add(pagina, nome, x, y, w, h,
        {"visualType": "card",
         "query": {"queryState": {"Values": {"projections": [proj(medida(nome_medida))]}}},
         "objects": {"labels": [{"properties": {"color": cor(c), "fontSize": L(f"{tam}D"), "fontFamily": L(FONTE_NUMERO)}}],
                     "categoryLabels": [{"properties": {"show": L("false")}}]}}, extra)


def barras(pagina, nome, x, y, w, h, cat, valor, cor_medida, dicas=(), ordenar_por=None, desc=False):
    qs = {"queryState": {"Category": {"projections": [proj(cat)]}, "Y": {"projections": [proj(medida(valor))]}}}
    if dicas:
        qs["queryState"]["Tooltips"] = {"projections": [proj(medida(d)) for d in dicas]}
    if ordenar_por is not None:
        qs["sortDefinition"] = {"sort": [{"field": ordenar_por, "direction": "Descending" if desc else "Ascending"}], "isDefaultSort": True}
    add(pagina, nome, x, y, w, h,
        {"visualType": "barChart", "query": qs,
         "objects": {
             "dataPoint": [{"properties": {"fill": {"solid": {"color": {"expr": medida(cor_medida)}}}},
                            "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}],
             "labels": [{"properties": {"show": L("true"), "color": cor(TINTA), "fontSize": L("12D")}}],
             "categoryAxis": [{"properties": {"show": L("true"), "labelColor": cor(TINTA), "fontSize": L("13D"), "showAxisTitle": L("false")}}],
             "valueAxis": [{"properties": {"show": L("false"), "gridlineShow": L("false"), "showAxisTitle": L("false")}}],
             "legend": [{"properties": {"show": L("false")}}]}})


def segmentador(pagina, nome, x, y, w, h, tabela):
    add(pagina, nome, x, y, w, h,
        {"visualType": "slicer",
         "query": {"queryState": {"Values": {"projections": [dict(proj(coluna(tabela, "segmento")), active=True)]}}},
         "objects": {"data": [{"properties": {"mode": L("'Basic'")}}],
                     "selection": [{"properties": {"singleSelect": L("true"), "strictSingleSelect": L("true")}}],
                     "general": [{"properties": {"orientation": L("1D"), "filter": {"filter": {
                         "Version": 2, "From": [{"Name": "s", "Entity": tabela, "Type": 0}],
                         "Where": [{"Condition": {"In": {
                             "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": "segmento"}}],
                             "Values": [[{"Literal": {"Value": "'Todos'"}}]]}}}]}}}}],
                     "header": [{"properties": {"show": L("false")}}],
                     "items": [{"properties": {"fontColor": cor(TINTA), "textSize": L("12D")}}]}})


def botao_proxima(pagina, nome, rotulo, destino):
    add(pagina, nome, 1560, 1008, 303, 54,
        {"visualType": "actionButton",
         "objects": {"icon": [{"properties": {"show": L("false")}}],
                     "text": [{"properties": {"show": L("true"), "text": L(f"'{rotulo}'"), "fontColor": cor(DESTAQUE),
                                              "fontSize": L("16D"), "bold": L("true"), "horizontalAlignment": L("'right'")},
                               "selector": {"id": "default"}}],
                     "fill": [{"properties": {"show": L("false")}}],
                     "outline": [{"properties": {"show": L("false")}}]}},
        {"visualLink": [{"properties": {"show": L("true"), "type": L("'PageNavigation'"), "navigationSection": L(f"'{destino}'")}}]})


ETAPAS = ["Introdução", "Quem usa", "O que pesa mais", "O que falta", "Conclusão"]


def moldura(p, n, l1, l2, sub, rodape, proxima, l2_medida=False, sub_medida=False, rod_medida=False, l1_medida=False):
    """Título em duas linhas, subtítulo, navegação, filetes e rodapé-ponte."""
    if l1_medida:
        titulo_dinamico(p, f"{p}_titulo1", 45, 22, 1830, 62, l1, 28, TINTA)
    else:
        texto(p, f"{p}_titulo1", 45, 25, 1830, 60, [(l1, 28, TINTA, True)])
    if l2_medida:
        titulo_dinamico(p, f"{p}_titulo2", 45, 84, 1830, 62, l2, 28, DESTAQUE)
    else:
        texto(p, f"{p}_titulo2", 45, 87, 1830, 60, [(l2, 28, DESTAQUE, True)])
    if sub_medida:
        titulo_dinamico(p, f"{p}_subtitulo", 45, 148, 1830, 40, sub, 13, TINTA2, neg=False)
    else:
        texto(p, f"{p}_subtitulo", 45, 150, 1830, 36, [(sub, 13, TINTA2, False)])
    texto(p, f"{p}_nav", 1460, 212, 405, 40, [(f"{n} de 5 · {ETAPAS[n - 1]}", 12, TINTA2, False)], alinhar="right")
    filete(p, f"{p}_filete_topo", 57, 284, 1806)
    filete(p, f"{p}_filete_rodape", 57, 998, 1806)
    if rod_medida:
        titulo_dinamico(p, f"{p}_rodape", 45, 1010, 1450, 54, rodape, 16, TINTA)
    else:
        texto(p, f"{p}_rodape", 45, 1012, 1450, 50, [(rodape, 16, TINTA, True)])
    if proxima:
        botao_proxima(p, f"{p}_proxima", f"{proxima[0]}  →", proxima[1])


FONTE = "Fonte: dados de TIC Domicílios 2025, Cetic.br/NIC.br (CC BY 4.0). Cálculos de Pedro Christo Reis. Margens com 200 pesos de réplica."

# ---------------------------------------------------------------- tela 1
p = "tela1"
moldura(p, 1, "Um em cada três brasileiros que usam internet já usa IA.", "Quem são, e o que falta para os outros dois?",
        "Um painel para o RH de uma empresa média que decide se vale um programa de capacitação em IA, e para quem.",
        "Comecemos pelo retrato: quem já usa IA no Brasil?", ("Quem usa", "tela2"))
texto(p, "t1_rot", 57, 315, 520, 32, [("USARAM IA NOS ÚLTIMOS 3 MESES", 12, TINTA2, True)])
texto(p, "t1_num", 57, 360, 560, 120, [("32,5%", 66, DESTAQUE, True)])
texto(p, "t1_num_txt", 57, 490, 540, 70, [("dos usuários de internet, Brasil, 2025 (±2,1 pontos; n = 18.045 entrevistados).", 13, TINTA, False)])
filete(p, "t1_f1", 57, 616, 519)
texto(p, "t1_ctx_rot", 57, 640, 520, 32, [("CONTEXTO, NÃO COMPARÁVEL", 12, TINTA2, True)])
texto(p, "t1_ctx_num", 57, 675, 520, 55, [("58º de 147", 26, TINTA, True)])
texto(p, "t1_ctx_txt", 57, 735, 540, 220, [
    ("economias: posição do Brasil no AI Diffusion Report da Microsoft (2º tri. de 2026), com 20,2% das pessoas de 15 a 64 anos usando IA.", 11, TINTA2, False), None,
    ("É telemetria dos produtos da Microsoft, não pesquisa: mede outra coisa e não se compara com os 32,5% da TIC.", 11, TINTA2, False)])
filete(p, "t1_vert", 643, 324, 2, 572)
texto(p, "t1_perg_rot", 710, 315, 1150, 32, [("A pergunta do RH", 16, TINTA, True)])
texto(p, "t1_perg", 710, 375, 1150, 50, [("Vale a pena um programa de capacitação em IA? Para quem, e com que conteúdo?", 17, TINTA, False)])
filete(p, "t1_f2", 710, 459, 1153)
texto(p, "t1_resp_rot", 710, 490, 1150, 32, [("O que este painel responde", 16, TINTA, True)])
for i, (num, tit, txt) in enumerate([("2", "Quem usa", "como o uso varia por escolaridade, idade e classe"),
                                     ("3", "O que pesa mais", "o que continua importando ao comparar pessoas de perfil parecido"),
                                     ("4", "O que falta", "o que quem não usa citou, e quanto disso um treinamento resolve"),
                                     ("5", "Conclusão", "três recomendações ao RH, cada uma ligada a um número")]):
    texto(p, f"t1_item{num}", 710, 560 + i * 76, 1150, 50,
          [(f"{num}   ", 20, NEBLINA, True), (f"{tit}   ", 14, TINTA, True), (txt, 14, TINTA, False)])
texto(p, "t1_fonte", 710, 905, 1150, 70, [("Microsoft AI Diffusion Report citado só como contexto, sem nenhum cálculo com ele.", 10, TINTA2, False), None, (FONTE, 10, TINTA2, False)])

# ---------------------------------------------------------------- tela 2
p = "tela2"
moldura(p, 2, "O uso de IA sobe com a escolaridade e cai com a idade.", "T2 título 2", "T2 subtítulo",
        "Essas características andam juntas. O que pesa mais quando se compara gente parecida?", ("O que pesa mais", "tela3"),
        l2_medida=True, sub_medida=True)
segmentador(p, "t2_seg", 57, 208, 300, 50, "Segmento T2")
texto(p, "t2_seg_txt", 365, 215, 600, 36, [("← segmentador: muda o título e todos os números", 11, TINTA2, False)])
texto(p, "t2_rot", 57, 315, 520, 32, [("SUPERIOR × FUNDAMENTAL", 12, TINTA2, True)])
cartao(p, "t2_num", 45, 350, 555, 120, "T2 diferença", 54, DESTAQUE)
titulo_dinamico(p, "t2_num_txt", 45, 480, 560, 100, "T2 texto diferença", 13, TINTA, neg=False)
filete(p, "t2_f1", 57, 616, 519)
texto(p, "t2_fatos_rot", 57, 640, 520, 32, [("FATOS DE APOIO", 12, TINTA2, True)])
cartao(p, "t2_fato1", 45, 678, 300, 60, "T2 fato classe", 26, TINTA)
texto(p, "t2_fato1_txt", 57, 740, 520, 32, [("na classe A+B × na classe DE", 12, TINTA, False)])
filete(p, "t2_f2", 57, 790, 519)
cartao(p, "t2_fato2", 45, 805, 300, 60, "T2 fato idade", 26, TINTA)
texto(p, "t2_fato2_txt", 57, 867, 520, 32, [("entre 16 e 24 anos × com 60 anos ou mais", 12, TINTA, False)])
filete(p, "t2_vert", 643, 324, 2, 572)
texto(p, "t2_graf_rot", 710, 315, 1150, 32, [("Quanto cada grupo usa IA", 16, TINTA, True)])
for i, (rot, med, y, h) in enumerate([("ESCOLARIDADE", "Uso escolaridade %", 360, 150), ("IDADE", "Uso idade %", 520, 220), ("CLASSE", "Uso classe %", 750, 150)]):
    texto(p, f"t2_bloco{i}", 710, y, 300, 28, [(rot, 11, TINTA2, True)])
    barras(p, f"t2_barras{i}", 710, y + 24, 1110, h - 30, coluna("Uso", "rotulo"), med, "Cor barra T2",
           dicas=("Uso margem",), ordenar_por=coluna("Uso", "rotulo"))
texto(p, "t2_nota", 710, 905, 1150, 80, [
    ("Todos os grupos mostrados passam na regra (n ≥ 300 e margem ≤ ±7,5 pontos); margens na dica de cada barra. "
     "Fora do gráfico: 10 a 15 anos (o público do RH é adulto) e analfabeto/educação infantil.", 10, TINTA2, False), None, (FONTE, 10, TINTA2, False)])

# ---------------------------------------------------------------- tela 3
p = "tela3"
moldura(p, 3, "Com perfis parecidos, escolaridade e idade são o que mais pesa.", "Superior: +28 pontos. 60 anos ou mais: −31.",
        "Diferença na chance de usar IA, mantendo o resto do perfil igual. Usuários de internet com 16 anos ou mais, 2025 (n = 16.891).",
        "Se escolaridade pesa tanto, o que impede quem não usa?", ("O que falta", "tela4"))
texto(p, "t3_rot", 57, 315, 520, 32, [("CURSO SUPERIOR × MÉDIO", 12, TINTA2, True)])
texto(p, "t3_num", 57, 360, 560, 120, [("+28,0", 66, DESTAQUE, True)])
texto(p, "t3_num_txt", 57, 490, 540, 90, [("pontos na chance de usar IA, entre pessoas de mesma idade, classe, área, região, sexo e cor ou raça.", 13, TINTA, False)])
filete(p, "t3_f1", 57, 621, 519)
texto(p, "t3_cor_rot", 57, 645, 520, 32, [("COR OU RAÇA", 12, TINTA2, True)])
texto(p, "t3_cor_txt", 57, 685, 560, 260, [(
    "Sem ajuste, pessoas pretas usam 5,9 pontos menos que brancas, e pardas, 8,1 menos. Com o resto do perfil igual, "
    "a diferença fica perto de zero (+1,5 e −1,9, não conclusivas). Ela acompanha classe, escolaridade e área, que também são "
    "desigualdades raciais: o modelo mostra por onde a diferença passa.", 12, TINTA, False)])
filete(p, "t3_vert", 643, 324, 2, 572)
texto(p, "t3_graf_rot", 710, 315, 1150, 32, [("Efeitos conclusivos, em pontos percentuais", 16, TINTA, True)])
texto(p, "t3_eixo", 710, 360, 1110, 30, [("←  menos uso   |   mais uso  →", 12, TINTA2, False)], alinhar="center")
barras(p, "t3_barras", 710, 395, 1110, 480, coluna("Efeitos", "rotulo"), "Efeito", "Cor efeito",
       dicas=("IC inferior", "IC superior"), ordenar_por=medida("Efeito"), desc=True)
texto(p, "t3_nota", 710, 885, 1150, 105, [
    ("Com o resto do perfil igual, sem diferença conclusiva: sexo, região e cor ou raça; também classe A+B, área rural e ocupação, perto do limite.", 10, TINTA2, False), None,
    ("Só efeitos significativos após correção de Holm (17 testes); intervalos de 95% na dica de cada barra. Associação, não causa. "
     "Análise pós-hoc com 16 anos ou mais (base das recomendações); o modelo pré-registrado está no notebook.", 10, TINTA2, False), None,
    (FONTE, 10, TINTA2, False)])

# ---------------------------------------------------------------- tela 4
p = "tela4"
moldura(p, 4, "T4 título 1", "T4 título 2", "T4 subtítulo", "T4 rodapé", ("Conclusão", "tela5"),
        l1_medida=True, l2_medida=True, sub_medida=True, rod_medida=True)
segmentador(p, "t4_seg", 57, 208, 560, 50, "Segmento")
texto(p, "t4_seg_txt", 625, 215, 600, 36, [("← segmentador: muda o título e todos os números", 11, TINTA2, False)])
texto(p, "t4_rot", 57, 315, 520, 32, [("SÓ BARREIRAS TREINÁVEIS", 12, TINTA2, True)])
cartao(p, "t4_num", 45, 350, 400, 120, "T4 só treináveis", 60, DESTAQUE)
texto(p, "t4_num_txt", 57, 480, 540, 80, [("dos que não usam citaram apenas não conhecer ou não saber usar, sem falta de interesse.", 13, TINTA, False)])
filete(p, "t4_f1", 57, 590, 519)
texto(p, "t4_fatos_rot", 57, 605, 520, 30, [("FATOS DE APOIO", 12, TINTA2, True)])
titulo_dinamico(p, "t4_fato1", 57, 640, 200, 56, "T4 alguma texto", 26, TINTA)  # cartão mostrava ponto decimal
texto(p, "t4_fato1_txt", 262, 640, 330, 56, [("citaram alguma barreira treinável (não conhecia ou não sabia usar)", 11, TINTA, False)])
filete(p, "t4_f2", 57, 708, 519)
titulo_dinamico(p, "t4_fato2", 57, 718, 200, 56, "T4 privacidade texto", 26, TINTA)
texto(p, "t4_fato2_txt", 262, 718, 330, 56, [("citaram preocupação com segurança ou privacidade", 11, TINTA, False)])
filete(p, "t4_f3", 57, 786, 519)
cartao(p, "t4_fato3", 45, 796, 260, 56, "T4 fato idade", 24, TINTA, dica_pagina="dicaidade")
texto(p, "t4_fato3_txt", 57, 855, 540, 70, [("citaram só barreiras treináveis: 60 anos ou mais × 25 a 34 (todos que não usam; passe o mouse para ver por idade)", 11, TINTA, False)])
filete(p, "t4_vert", 643, 324, 2, 572)
texto(p, "t4_graf_rot", 710, 315, 1150, 32, [("Quem não usa, dividido pelo que citou (cada pessoa em um grupo; soma 100%)", 16, TINTA, True)])
barras(p, "t4_barras", 710, 370, 1110, 500, coluna("Barreiras", "categoria"), "Barreira %", "Cor barra T4",
       dicas=("Barreira margem", "Barreira definição"), ordenar_por=coluna("Barreiras", "categoria"))
texto(p, "t4_nota", 710, 885, 1150, 105, [
    ("Todos os valores da tela passam na regra do projeto (n ≥ 300 e margem ≤ ±7,5 pontos); margens e definições na dica de cada barra. "
     "Treináveis = não conhecia ou não sabia usar. A base não identifica o motivo principal, e pode haver tendência a responder \"sim\" a vários itens. "
     "Hipótese, não resultado: mostrar usos práticos pode alcançar parte de quem citou só falta de interesse.", 10, TINTA2, False), None,
    (FONTE, 10, TINTA2, False)])

# ---------------------------------------------------------------- tela 5
p = "tela5"
moldura(p, 5, "Um treinamento ajuda, mas não alcança todos do mesmo jeito.", "Três recomendações ao RH.",
        "Cada recomendação parte de um número das telas anteriores. As recomendações são opinião; os números, estimativas.",
        "Dados, código e método: github.com/pedrodalapacha/quem-usa-ia-no-brasil", None)
recs = [("+28 / −31", "pontos · telas 3 e 4", "Comece por quem tem menos escolaridade e mais idade.",
         "São os que menos usam, mesmo comparando perfis parecidos, e os que mais citam barreiras treináveis: 32,3% dos não usuários com 60+ citam só elas."),
        ("66,3%", "citaram barreira treinável · tela 4", "Faça um treinamento prático, com ferramentas e tarefas do dia a dia.",
         "Não conhecer e não saber usar são as barreiras que um treinamento resolve. Inclua regras de uso seguro de dados: 63,3% citaram privacidade."),
        ("28,6%", "citaram só falta de interesse · tela 4", "Para quem citou só falta de interesse, mostre usos, não ensine.",
         "Entre as faixas que passam na regra, é mais comum de 25 a 34 anos (41%, tela 4). Exemplos do próprio trabalho podem mudar o \"não preciso\". "
         "É hipótese, não resultado: vale medir num piloto.")]
for i, (num, rot, tit, txt) in enumerate(recs):
    y = 360 + i * 178
    texto(p, f"t5_n{i}", 57, y, 70, 70, [(str(i + 1), 36, NEBLINA, True)])
    texto(p, f"t5_v{i}", 140, y, 520, 65, [(num, 34, DESTAQUE, True)])
    texto(p, f"t5_r{i}", 140, y + 68, 520, 32, [(rot, 11, TINTA2, False)])
    texto(p, f"t5_t{i}", 770, y + 2, 1095, 40, [(tit, 17, TINTA, True)])
    texto(p, f"t5_x{i}", 770, y + 48, 1095, 80, [(txt, 13, TINTA, False)])
    if i < 2:
        filete(p, f"t5_f{i}", 57, y + 150, 1806)
texto(p, "t5_nota", 57, 900, 1800, 70, [
    ("Números de 2025, autodeclarados, com margem de 95%. São associações, não causas: o efeito de um programa se mede com um piloto e um grupo de comparação.", 10, TINTA2, False), None,
    (FONTE, 10, TINTA2, False)])

# ---------------------------------------------------------------- dica de ferramenta: barreiras por idade
p = "dicaidade"
texto(p, "di_tit", 12, 8, 536, 34, [("Por idade, entre todos que não usam (16 anos ou mais)", 12, TINTA, True)])
# rótulos das séries: quadrado na cor da barra e nome em tinta (a Neblina não tem contraste para texto)
texto(p, "di_chave", 12, 42, 536, 30, [("■ ", 13, DESTAQUE, True), ("Só barreiras treináveis", 11, TINTA, True),
                                       ("      ■ ", 13, NEBLINA, True), ("Só falta de interesse", 11, TINTA, True)])
add(p, "di_barras", 12, 74, 536, 370,
    {"visualType": "clusteredBarChart",
     "query": {"queryState": {"Category": {"projections": [proj(coluna("Barreiras", "faixa"))]},
                              "Y": {"projections": [proj(medida("Só barreiras treináveis")), proj(medida("Só falta de interesse"))]}},
               "sortDefinition": {"sort": [{"field": coluna("Barreiras", "faixa"), "direction": "Ascending"}], "isDefaultSort": True}},
     "objects": {"dataPoint": [{"properties": {"fill": cor(DESTAQUE)}, "selector": {"metadata": "Medidas.Só barreiras treináveis"}},
                               {"properties": {"fill": cor(NEBLINA)}, "selector": {"metadata": "Medidas.Só falta de interesse"}}],
                 "labels": [{"properties": {"show": L("true"), "color": cor(TINTA), "fontSize": L("10D")}}],
                 "categoryAxis": [{"properties": {"show": L("true"), "labelColor": cor(TINTA), "fontSize": L("10D"), "showAxisTitle": L("false")}}],
                 "valueAxis": [{"properties": {"show": L("false"), "gridlineShow": L("false")}}],
                 "legend": [{"properties": {"show": L("false")}}]}})
texto(p, "di_nota", 12, 448, 536, 40, [("* Uma das barras tem amostra insuficiente: o grupo não passa na regra (n ≥ 300 e margem ≤ ±7,5 pontos).", 9, TINTA2, False)])

# =====================================================================
# Gravação do relatório
# =====================================================================
paginas_def = {"tela1": ("1 · Introdução", 1920, 1080), "tela2": ("2 · Quem usa", 1920, 1080), "tela3": ("3 · O que pesa mais", 1920, 1080),
               "tela4": ("4 · O que falta", 1920, 1080), "tela5": ("5 · Conclusão", 1920, 1080), "dicaidade": ("Dica: barreiras por idade", 560, 500)}
pg = DEF / "pages"
if pg.exists():
    shutil.rmtree(pg)
pg.mkdir(parents=True)
for pid, (nome, w, h) in paginas_def.items():
    d = pg / pid
    (d / "visuals").mkdir(parents=True)
    page = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": pid, "displayName": nome, "displayOption": "FitToPage", "height": h, "width": w}
    if pid == "dicaidade":
        page["pageBinding"] = {"name": "dicaidade_binding", "type": "Tooltip", "parameters": []}
        page["visibility"] = "HiddenInViewMode"
    # interações: gráficos de barras não filtram nem realçam os outros visuais (os segmentadores continuam valendo)
    graficos = [v["name"] for v in paginas[pid] if v["visual"]["visualType"] in ("barChart", "clusteredBarChart")]
    interacoes = [{"source": g, "target": v["name"], "type": "NoFilter"} for g in graficos for v in paginas[pid] if v["name"] != g]
    if interacoes:
        page["visualInteractions"] = interacoes
    (d / "page.json").write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")
    for v in paginas[pid]:
        vd = d / "visuals" / v["name"]
        vd.mkdir()
        (vd / "visual.json").write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
(pg / "pages.json").write_text(json.dumps({
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
    "pageOrder": list(paginas_def), "activePageName": "tela1"}, ensure_ascii=False, indent=2), encoding="utf-8")

# Tema Ipê
tema = {
    "name": "",  # preenchido abaixo: igual ao nome do arquivo
    "dataColors": [DESTAQUE, NEBLINA, TINTA2, "#C9C5DA", TINTA],
    "background": PLANO, "foreground": TINTA, "tableAccent": DESTAQUE,
    "textClasses": {
        "title": {"fontFace": "Segoe UI", "color": TINTA, "fontSize": 14},
        "label": {"fontFace": "Segoe UI", "color": TINTA, "fontSize": 11},
        "callout": {"fontFace": "Segoe UI", "color": TINTA, "fontSize": 28},
    },
    "visualStyles": {
        "*": {"*": {"background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}]}},
        "page": {"*": {"background": [{"color": {"solid": {"color": PLANO}}, "transparency": 0}],
                       "outspace": [{"color": {"solid": {"color": PLANO}}, "transparency": 0}]}},
    },
}
rr = RP / "StaticResources" / "RegisteredResources"
rr.mkdir(parents=True, exist_ok=True)
# nome do arquivo = "name" do tema = referência no report.json; o sufixo vem do conteúdo,
# então muda a cada edição e o Desktop não usa um tema antigo do cache
import hashlib
ARQ_TEMA = "Ipe-" + hashlib.sha1(json.dumps(tema, sort_keys=True).encode()).hexdigest()[:8] + ".json"
tema["name"] = ARQ_TEMA
for antigo in rr.glob("Ipe*.json"):
    antigo.unlink()
(rr / ARQ_TEMA).write_text(json.dumps(tema, ensure_ascii=False, indent=2), encoding="utf-8")
rep = json.loads((DEF / "report.json").read_text(encoding="utf-8"))
base = rep["themeCollection"]["baseTheme"]
rep["themeCollection"]["customTheme"] = {"name": ARQ_TEMA, "reportVersionAtImport": base.get("reportVersionAtImport"),
                                         "type": "RegisteredResources"}
rep["resourcePackages"] = [r for r in rep.get("resourcePackages", []) if r["name"] != "RegisteredResources"] + [
    {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": ARQ_TEMA, "path": ARQ_TEMA, "type": "CustomTheme"}]}]
(DEF / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

for arq, esquema in [(BASE / f"{NOME}.pbip", "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json"),
                     (RP / "definition.pbir", "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json")]:
    conteudo = json.loads(arq.read_text(encoding="utf-8"))
    arq.write_text(json.dumps({"$schema": esquema, **{k: v for k, v in conteudo.items() if k != "$schema"}}, ensure_ascii=False, indent=2), encoding="utf-8")

print("páginas:", {k: len(v) for k, v in paginas.items()}, "| medidas:", len(MEDIDAS))
