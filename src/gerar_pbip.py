"""Gera o modelo semântico (TMDL) e o relatório (PBIR) do painel, a partir das prévias aprovadas.

Pergunta: como montar, sem cliques, o painel "A IA se espalha rápido, mas de forma desigual: onde o
Brasil está?" (escopo v7, 6 telas: Introdução, Mundo, Quem usa, Quem não usa, Empresas, Conclusão)?

Lê os marts de data/marts/ pelo parâmetro PastaDados (Power Query). Rodar da raiz do projeto.
Escreve só dentro de powerbi/power-bi-quem-usa-ia-no-brasil.*"""
import hashlib
import json
import shutil
from pathlib import Path

BASE = Path("powerbi")
NOME = "power-bi-quem-usa-ia-no-brasil"
SM = BASE / f"{NOME}.SemanticModel" / "definition"
RP = BASE / f"{NOME}.Report"
DEF = RP / "definition"

# Paleta Ipê quente (aprovada em 11/12/2026 a partir da prévia da tela 2)
TINTA = "#3D1C5C"     # ameixa: título (linha 1), rótulos de seção (ajuste do Pedro, 12/12/2026), números de apoio e corpo
TINTA2 = "#84618F"    # malva: subtítulos, notas e fontes
FILETE = TINTA2       # filetes na mesma malva
PLANO = "#FFFAF3"     # fundo: tom quase branco derivado de #FFDBAE
DESTAQUE = "#6C4CF0"  # Ipê-roxo: 2ª linha do título, número grande, barras e rótulos que provam o título, texto dos links
NEBLINA = "#A8A3BE"   # barras comuns
CORAL = "#E8694A"     # só marca de referência: a barra "Mundo" da tela 2, pela medida "Cor Mundo" (3:1 sobre o fundo); nunca em texto
PESSEGO = "#FFC08A"   # só o sublinhado dos links
SO_MARCA = {NEBLINA, CORAL, PESSEGO}  # cores que nunca vão em texto
# fontes no formato que o Power BI grava, com a lista de reserva (sem ela o cartão cai numa fonte serifada)
FONTE_TEXTO = "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'"
FONTE_NUMERO = "'''Segoe UI Bold'', wf_segoe-ui_bold, helvetica, arial, sans-serif'"
PASTA_PADRAO = r"C:\quem-usa-ia-no-brasil\data\marts" + "\\"  # exemplo neutro; cada um ajusta o parâmetro
H9 = "% das empresas (10+ pessoas); pergunta só a empresas com TI"

# Tipografia por tipo de texto (pt), ajustada à mão pelo Pedro no Desktop em 11/12 e 12/12/2026.
T_SUB = 20      # subtítulo (telas 2 a 6; a tela 1 usa T_SUB1)
T_SUB1 = 18     # subtítulo da tela 1
T_ROT = 16      # rótulo de seção (BRASIL, 2º TRI. DE 2026; FATOS DE APOIO...)
T_CORPO = 16    # texto de apoio do número grande, textos dos fatos, itens do índice
T_GRANDE = 20   # títulos dos gráficos, textos dos fatos da tela 5, títulos e rótulos da tela 6
T_MEDIO = 18    # textos de apoio maiores (tela 1, contexto da tela 3, linhas da tela 6)
T_NOTA = 14     # fontes e dicas de uso (sempre em TINTA2)
T_RESSALVA = 16 # ressalvas da tela 1, dica do seletor e próximos passos (eram T_NOTA; o Pedro subiu para 16)
T_EIXO = 16     # nomes no eixo dos gráficos e itens do seletor
T_DADOS = 16    # rótulos de dados dos gráficos


def contraste(c1, c2):
    """Razão de contraste WCAG entre duas cores hex."""
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    a, b = sorted([lum(c1), lum(c2)])
    return (b + 0.05) / (a + 0.05)


def cor_de_texto(c, t="(sem texto)"):
    """Regra: nenhum texto em Neblina, coral ou pêssego, e todo texto com pelo menos 4,5:1 sobre o fundo."""
    assert c.upper() not in SO_MARCA, f"texto em cor só de marca ({c}): {t!r}"
    assert contraste(c, PLANO) >= 4.5, f"texto sem contraste 4,5:1 ({c}, {contraste(c, PLANO):.2f}): {t!r}"
    return c


for c in (TINTA, TINTA2, DESTAQUE):
    cor_de_texto(c)
assert contraste(CORAL, PLANO) >= 3, "coral abaixo de 3:1 para marca de gráfico"


def largura_texto(t, pt, negrito=True):
    """Largura aproximada do texto em px da tela (1 pt = 4/3 px), pela Segoe UI instalada no Windows."""
    try:
        from PIL import ImageFont
        f = ImageFont.truetype("segoeuib.ttf" if negrito else "segoeui.ttf", round(pt * 4 / 3))
        return f.getlength(t)
    except (ImportError, OSError):
        return len(t) * pt * 4 / 3 * 0.58

# Posições ajustadas à mão no Desktop (11/12/2026): nome do visual -> campos de position que mudam.
POSICAO_MANUAL = {
    "t1_item6_txt": {"y": 817.5, "height": 35},
    "tela2_filete_topo": {"x": 60, "y": 232.5},
    "t2_rot": {"x": 57.5, "y": 257.5}, "t2_num": {"x": 57.5, "y": 295}, "t2_num_txt": {"x": 57.5, "y": 452.5},
    "t2_f1": {"x": 57.5, "y": 537.5}, "t2_fatos_rot": {"x": 57.5, "y": 570}, "t2_fato1": {"x": 57.5, "y": 610},
    "t2_fato1_txt": {"x": 57.5, "y": 670}, "t2_f2": {"x": 57.5, "y": 735}, "t2_fato2": {"x": 57.5, "y": 767.5},
    "t2_graf_rot": {"y": 252.5},
    "t4_f1": {"x": 57.5, "y": 560}, "t4_fatos_rot": {"x": 57.5, "y": 585},
    "t4_fato1_txt": {"x": 262.5, "y": 635, "height": 75},
    "t4_fato3": {"x": 42.5, "y": 797.5, "width": 202.5, "height": 57.5},
    "t4_fato3_txt": {"x": 262.5, "y": 797.5, "width": 340, "height": 115},
    "t5_seg": {"x": 45, "y": 207.5, "width": 380, "height": 77.5}, "t5_seg_txt": {"y": 230},
}
# Correções depois do ajuste manual: com notas a 14pt, as caixas abaixo tinham barra de rolagem.
POSICAO_MANUAL.update({
    "t1_fonte": {"y": 870, "height": 100},
})
# Segundo ajuste manual do Pedro no Desktop (12/12/2026): gráficos maiores (as notas embaixo saíram),
# números e fatos reposicionados.
POSICAO_MANUAL.update({
    "t1_rot0": {"x": 57.5, "height": 35},
    "t2_barras": {"x": 672.5, "y": 295, "width": 1187.5, "height": 702.5},
    "t2_fato2_txt": {"x": 58, "y": 828, "height": 75},
    "t3_barras": {"height": 602.5},
    # tela 3: números alinhados à esquerda como na tela 5; texto do contexto em 2 linhas e ~12px até o aviso (revisão de 12/12/2026)
    "t3_num": {"x": 57.5, "width": 560},
    "t3_ctx_num": {"x": 57.5, "y": 672, "width": 520, "height": 82},
    "t3_ctx_txt": {"x": 58, "y": 742, "height": 72},
    "t4_barras": {"width": 1142.5, "height": 627.5},
    "t4_fato1": {"x": 58, "y": 636}, "t4_fato2": {"x": 58},
    "t5_barras": {"y": 370, "height": 628},
    # tela 5: alturas do ajuste do Pedro, coluna esquerda alinhada à esquerda como nas telas 2 e 4 (pedido de 12/12/2026)
    "t5_num": {"x": 57.5, "y": 370, "width": 560, "height": 122.5},
    "t5_num_txt": {"x": 57.5, "y": 500, "width": 540, "height": 65},
    "t5_f1": {"x": 58, "y": 588}, "t5_fatos_rot": {"x": 58, "y": 610},
    "t5_fato1": {"x": 57.5, "y": 655, "width": 520, "height": 57.5},
    "t5_fato1_txt": {"x": 57.5, "y": 712.5, "width": 540, "height": 45},
    "t5_f2": {"x": 57.5, "y": 767.5},
    "t5_fato2": {"x": 57.5, "y": 795, "width": 520, "height": 60},
    "t5_fato2_txt": {"x": 57.5, "y": 850, "width": 540, "height": 48},
    "t6_r0": {"x": 57.5, "y": 382.5, "height": 50}, "t6_r1": {"x": 57.5, "y": 542.5, "height": 50},
    "t6_r2": {"x": 57.5, "y": 702.5, "height": 50},
})

# =====================================================================
# MODELO SEMÂNTICO (TMDL)
# =====================================================================
def q(s):
    """Nome entre aspas simples quando tem espaço, símbolo ou acento."""
    return f"'{s}'" if any(ch in s for ch in " %()×-.") or not s.isascii() else s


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
            out.append(f"\t\tsortByColumn: {q(sort)}")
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

# ---------------------------------------------------------------- Mundo (Microsoft AI Diffusion)
mundo_cols = [("economia_pt", T, None, False), ("tipo", T, None, False), ("posicao_mundo", I, None, False),
              ("h1_2025", D, None, False), ("q2_2026", D, None, False)]
mundo_m = [
    "let",
    PASTA,
    '    Fonte = Parquet.Document(File.Contents(Pasta & "microsoft_ai_diffusion.parquet")),',
    "    // tela 2: os 19 países da América Latina e a linha do mundo (valor do relatório)",
    '    Sel = Table.SelectRows(Fonte, each [america_latina] = true or [tipo] = "Mundo"),',
    '    Cols = Table.SelectColumns(Sel, {"economia_pt", "tipo", "posicao_mundo", "h1_2025", "q2_2026"}),',
    '    Tipos = Table.TransformColumnTypes(Cols, {{"economia_pt", type text}, {"tipo", type text}, {"posicao_mundo", Int64.Type}, {"h1_2025", type number}, {"q2_2026", type number}})',
    "in",
    "    Tipos",
]

# ---------------------------------------------------------------- Empresas (TIC Empresas, base por empresa)
emp_cols = [("recorte_tipo", T, None, False), ("rotulo", T, None, False),
            ("Setor", T, None, False), ("Porte", T, None, False), ("Região", T, None, False),
            ("p_2024", D, None, False), ("m_2024", D, None, False), ("p_2025", D, None, False), ("m_2025", D, None, False),
            ("n_2025", I, None, False), ("dif", D, None, False), ("m_dif", D, None, False),
            ("status_variacao", T, None, False), ("variacao_texto", T, None, False)]
emp_m = [
    "let",
    PASTA,
    '    Fonte = Parquet.Document(File.Contents(Pasta & "empresas_uso_ia.parquet")),',
    "    // só a base por empresa entra no gráfico; os setores agrupados em Serviços ficam na nota",
    '    Base = Table.SelectRows(Fonte, each [fonte] = "base_por_empresa" and [recorte_tipo] <> "Total"),',
    "    // uma coluna por recorte, para o parâmetro de campo trocar o eixo do gráfico",
    '    S = Table.AddColumn(Base, "Setor", each if [recorte_tipo] = "Setor" then [rotulo] else null, type text),',
    '    P = Table.AddColumn(S, "Porte", each if [recorte_tipo] = "Porte" then [rotulo] else null, type text),',
    '    R = Table.AddColumn(P, "Região", each if [recorte_tipo] = "Região" then [rotulo] else null, type text),',
    '    Cols = Table.SelectColumns(R, {"recorte_tipo", "rotulo", "Setor", "Porte", "Região", "p_2024", "m_2024", "p_2025", "m_2025", "n_2025", "dif", "m_dif", "status_variacao", "variacao_texto"}),',
    '    Tipos = Table.TransformColumnTypes(Cols, {{"recorte_tipo", type text}, {"rotulo", type text}, {"p_2024", type number}, {"m_2024", type number}, {"p_2025", type number}, {"m_2025", type number}, {"n_2025", Int64.Type}, {"dif", type number}, {"m_dif", type number}, {"status_variacao", type text}, {"variacao_texto", type text}})',
    "in",
    "    Tipos",
]

# parâmetro de campo: o seletor Setor | Porte | Região troca a coluna do eixo do gráfico da tela 5
RECORTE_TMDL = """table Recorte

\tcolumn Recorte
\t\tdataType: string
\t\tsummarizeBy: none
\t\tsourceColumn: [Value1]
\t\tsortByColumn: 'Recorte Ordem'

\t\trelatedColumnDetails
\t\t\tgroupByColumn: 'Recorte Campos'

\tcolumn 'Recorte Campos'
\t\tdataType: string
\t\tisHidden
\t\tsummarizeBy: none
\t\tsourceColumn: [Value2]
\t\tsortByColumn: 'Recorte Ordem'

\t\textendedProperty ParameterMetadata = {"version":3,"kind":2}

\tcolumn 'Recorte Ordem'
\t\tdataType: int64
\t\tisHidden
\t\tformatString: 0
\t\tsummarizeBy: sum
\t\tsourceColumn: [Value3]

\tpartition Recorte = calculated
\t\tmode: import
\t\tsource =
\t\t\t\t{
\t\t\t\t    ("Setor", NAMEOF('Empresas'[Setor]), 0),
\t\t\t\t    ("Porte", NAMEOF('Empresas'[Porte]), 1),
\t\t\t\t    ("Região", NAMEOF('Empresas'[Região]), 2)
\t\t\t\t}

"""

# ---------------------------------------------------------------- Barreiras (TIC Domicílios, quem não usa)
bar_cols = [("indicador", T, None, False), ("dimensao", T, None, False),
            ("grupo", T, None, False), ("categoria", T, "ordem_categoria", False), ("ordem_categoria", I, None, True),
            ("definicao", T, None, False), ("n", I, None, False), ("proporcao", D, None, False),
            ("margem", D, None, False), ("passa_regra", B, None, False),
            ("faixa", T, "ordem_faixa", False), ("ordem_faixa", I, None, True)]
bar_m = [
    "let",
    PASTA,
    '    Fonte = Parquet.Document(File.Contents(Pasta & "barreiras_por_grupo.parquet")),',
    '    Cats = [div_so_treinaveis = {"Só não conhecer ou não saber usar", 1, "Citaram não conhecer ou não saber usar, e não citaram falta de interesse."},',
    '            div_mistas = {"Isso e falta de interesse", 2, "Citaram não conhecer ou não saber usar, e também falta de interesse."},',
    '            div_so_falta_interesse = {"Só falta de interesse", 3, "Citaram falta de interesse ou necessidade, sem citar não conhecer nem não saber usar."},',
    '            div_nenhuma_de_a_b_c = {"Só privacidade ou outro motivo", 4, "Não citaram falta de interesse, desconhecimento nem falta de habilidade. A grande maioria citou privacidade; inclui 18 entrevistados (0,1%) que não citaram nenhum motivo."}],',
    '    C1 = Table.AddColumn(Fonte, "categoria", each if Record.HasFields(Cats, [indicador]) then Record.Field(Cats, [indicador]){0} else null, type text),',
    '    C2 = Table.AddColumn(C1, "ordem_categoria", each if [categoria] <> null then Record.Field(Cats, [indicador]){1} else 99, Int64.Type),',
    '    C3 = Table.AddColumn(C2, "definicao", each if [categoria] <> null then Record.Field(Cats, [indicador]){2} else null, type text),',
    "    // faixa curta só para 16 anos ou mais (a mesma idade do modelo da tela 3; 10 a 15 fica de fora da dica por idade)",
    '    Faixas = [#"De 16 a 24 anos" = {"16 a 24", 1}, #"De 25 a 34 anos" = {"25 a 34", 2}, #"De 35 a 44 anos" = {"35 a 44", 3},',
    '              #"De 45 a 59 anos" = {"45 a 59", 4}, #"De 60 anos ou mais" = {"60 ou mais", 5}],',
    "    // faixas em que alguma barra da dica não passa na regra ganham \" *\" (explicado na nota da dica)",
    '    Falha = List.Distinct(Table.SelectRows(C3, each [dimensao] = "FAIXA ETÁRIA" and List.Contains({"div_so_treinaveis", "div_so_falta_interesse"}, [indicador]) and [passa_regra] <> true)[grupo]),',
    '    C4 = Table.AddColumn(C3, "faixa", each if [dimensao] = "FAIXA ETÁRIA" and Record.HasFields(Faixas, [grupo]) then Record.Field(Faixas, [grupo]){0} & (if List.Contains(Falha, [grupo]) then " *" else "") else null, type text),',
    '    C5 = Table.AddColumn(C4, "ordem_faixa", each if [faixa] <> null then Record.Field(Faixas, [grupo]){1} else 99, Int64.Type),',
    '    Sel = Table.SelectColumns(C5, {"indicador", "dimensao", "grupo", "categoria", "ordem_categoria", "definicao", "n", "proporcao", "margem", "passa_regra", "faixa", "ordem_faixa"}),',
    '    Tipos = Table.TransformColumnTypes(Sel, {{"indicador", type text}, {"dimensao", type text}, {"grupo", type text}, {"n", Int64.Type}, {"proporcao", type number}, {"margem", type number}, {"passa_regra", type logical}})',
    "in",
    "    Tipos",
]

# ---------------------------------------------------------------- Efeitos (modelo de 16 anos ou mais)
ef_cols = [("efeito", T, None, False), ("rotulo", T, None, False), ("destaque", B, None, False),
           ("efeito_pp", D, None, False), ("margem_pp", D, None, False), ("ic_inf", D, None, False),
           ("ic_sup", D, None, False), ("p_holm", D, None, False), ("significativo_holm", B, None, False),
           ("sem_ajuste", T, None, False)]
ef_m = [
    "let",
    PASTA,
    '    Fonte = Parquet.Document(File.Contents(Pasta & "efeitos_marginais.parquet")),',
    "    // modelo de 16 anos ou mais (o pré-registrado, com 10 a 15 anos, está no notebook)",
    '    So16 = Table.SelectRows(Fonte, each Text.StartsWith([modelo], "16 anos")),',
    '    Nomes = [#"Escolaridade: Superior vs Médio" = "Superior × médio", #"Faixa etária: 16 a 24 vs 25 a 34" = "16 a 24 anos × 25 a 34",',
    '             #"Classe: DE vs C" = "Classe DE × C", #"Escolaridade: Até fundamental vs Médio" = "Até fundamental × médio",',
    '             #"Faixa etária: 35 a 44 vs 25 a 34" = "35 a 44 anos × 25 a 34", #"Faixa etária: 45 a 59 vs 25 a 34" = "45 a 59 anos × 25 a 34",',
    '             #"Faixa etária: 60 ou mais vs 25 a 34" = "60 anos ou mais × 25 a 34"],',
    "    // só os efeitos conclusivos (significativos após Holm) ganham rótulo e aparecem no gráfico",
    '    R = Table.AddColumn(So16, "rotulo", each if [significativo_holm] and Record.HasFields(Nomes, [efeito]) then Record.Field(Nomes, [efeito]) else null, type text),',
    '    Dq = Table.AddColumn(R, "destaque", each List.Contains({"Escolaridade: Superior vs Médio", "Faixa etária: 60 ou mais vs 25 a 34"}, [efeito]), type logical),',
    "    // dica: os percentuais sem ajuste dos dois grupos comparados, do mart de uso (todos os usuários de internet)",
    '    Uso = Parquet.Document(File.Contents(Pasta & "uso_ia_por_grupo.parquet")),',
    '    Pct = (d, g, rot) => let r = Table.SelectRows(Uso, each [dimensao] = d and [grupo] = g) in rot & " " & (if Table.RowCount(r) = 1 then Number.ToText(r{0}[proporcao], "N1", "pt-BR") & "%" else "—"),',
    '    Ge = "GRAU DE INSTRUÇÃO", Fe = "FAIXA ETÁRIA", Cl = "CLASSE (A+B, C, DE)",',
    '    Pares = [#"Escolaridade: Superior vs Médio" = {Ge, "Superior", "Superior", "Médio", "Médio"},',
    '             #"Escolaridade: Até fundamental vs Médio" = {Ge, "Fundamental", "Fundamental", "Médio", "Médio"},',
    '             #"Faixa etária: 16 a 24 vs 25 a 34" = {Fe, "De 16 a 24 anos", "16 a 24 anos", "De 25 a 34 anos", "25 a 34"},',
    '             #"Faixa etária: 35 a 44 vs 25 a 34" = {Fe, "De 35 a 44 anos", "35 a 44 anos", "De 25 a 34 anos", "25 a 34"},',
    '             #"Faixa etária: 45 a 59 vs 25 a 34" = {Fe, "De 45 a 59 anos", "45 a 59 anos", "De 25 a 34 anos", "25 a 34"},',
    '             #"Faixa etária: 60 ou mais vs 25 a 34" = {Fe, "De 60 anos ou mais", "60 ou mais", "De 25 a 34 anos", "25 a 34"},',
    '             #"Classe: DE vs C" = {Cl, "DE", "Classe DE", "C", "C"}],',
    '    Sa = Table.AddColumn(Dq, "sem_ajuste", each if Record.HasFields(Pares, [efeito]) then let x = Record.Field(Pares, [efeito]) in Pct(x{0}, x{1}, x{2}) & " · " & Pct(x{0}, x{3}, x{4}) else null, type text),',
    '    Sel = Table.SelectColumns(Sa, {"efeito", "rotulo", "destaque", "efeito_pp", "margem_pp", "ic_inf", "ic_sup", "p_holm", "significativo_holm", "sem_ajuste"}),',
    '    Tipos = Table.TransformColumnTypes(Sel, {{"efeito", type text}, {"efeito_pp", type number}, {"margem_pp", type number}, {"ic_inf", type number}, {"ic_sup", type number}, {"p_holm", type number}, {"significativo_holm", type logical}})',
    "in",
    "    Tipos",
]

P = '0.0"%"'
TOT = 'Barreiras[dimensao] = "TOTAL"'  # todos os usuários de internet que não usam IA
MEDIDAS = [
    # ---------- tela 2 (Mundo)
    ("Uso de IA no 2º tri. de 2026", "IF(NOT ISBLANK(SELECTEDVALUE(Mundo[economia_pt])), MAX(Mundo[q2_2026]))", P),
    ("Em meados de 2025", "IF(NOT ISBLANK(SELECTEDVALUE(Mundo[economia_pt])), MAX(Mundo[h1_2025]))", P),
    ("Posição entre 147 economias", "IF(NOT ISBLANK(SELECTEDVALUE(Mundo[economia_pt])), MAX(Mundo[posicao_mundo]))", '0"º"'),
    ("Cor Mundo", f'SWITCH(SELECTEDVALUE(Mundo[tipo]), "Brasil", "{DESTAQUE}", "Mundo", "{CORAL}", "{NEBLINA}")', None),
    # ---------- tela 3 (Quem usa)
    ("Efeito", "VAR r = SELECTEDVALUE(Efeitos[rotulo]) RETURN IF(NOT ISBLANK(r), MAX(Efeitos[efeito_pp]))", '+0.0;"−"0.0;0.0'),  # menos tipográfico (U+2212)
    ("IC inferior", "IF(NOT ISBLANK(SELECTEDVALUE(Efeitos[rotulo])), MAX(Efeitos[ic_inf]))", '+0.0;"−"0.0;0.0'),  # menos tipográfico (U+2212)
    ("IC superior", "IF(NOT ISBLANK(SELECTEDVALUE(Efeitos[rotulo])), MAX(Efeitos[ic_sup]))", '+0.0;"−"0.0;0.0'),  # menos tipográfico (U+2212)
    ("Sem ajuste", "IF(NOT ISBLANK(SELECTEDVALUE(Efeitos[rotulo])), SELECTEDVALUE(Efeitos[sem_ajuste]))", None),
    ("Cor efeito", f'IF(MAXX(Efeitos, INT(Efeitos[destaque])) = 1, "{DESTAQUE}", "{NEBLINA}")', None),
]
# ---------- tela 4 (Quem não usa): sempre todos os usuários de internet que não usam
for nome, ind in [("T4 só conhecer", "div_so_treinaveis"), ("T4 algum conhecer", "tem_barreira_treinavel"), ("T4 privacidade", "privacidade")]:
    MEDIDAS.append((nome, f'CALCULATE(MAX(Barreiras[proporcao]), REMOVEFILTERS(Barreiras), {TOT}, Barreiras[indicador] = "{ind}")', P))
MEDIDAS += [
    # fatos como texto: no cartão, FORMAT saiu com ponto decimal (o visual consulta com outra
    # configuração regional); estes textos vão num título dinâmico, que mostra a vírgula
    ("T4 algum texto", 'VAR v = [T4 algum conhecer] RETURN IF(ISBLANK(v), "—", SUBSTITUTE(FORMAT(v, "0.0"), ".", ",") & "%")', None),
    ("T4 só conhecer texto", 'VAR v = [T4 só conhecer] RETURN IF(ISBLANK(v), "—", SUBSTITUTE(FORMAT(v, "0.0"), ".", ",") & "%")', None),
    ("T4 privacidade texto", 'VAR v = [T4 privacidade] RETURN IF(ISBLANK(v), "—", SUBSTITUTE(FORMAT(v, "0.0"), ".", ",") & "%")', None),
    ("Barreira %", f"VAR c = SELECTEDVALUE(Barreiras[categoria]) RETURN IF(NOT ISBLANK(c), CALCULATE(MAX(Barreiras[proporcao]), {TOT}))", P),
    ("Margem de erro", f"VAR c = SELECTEDVALUE(Barreiras[categoria]) RETURN IF(NOT ISBLANK(c), CALCULATE(MAX(Barreiras[margem]), {TOT}))", '"±"0.0'),
    # quem trabalha = ocupados (PEA 1 a 3, inclusive afastados), incluindo autônomos e empregadores
    ("Entre quem trabalha", 'VAR c = SELECTEDVALUE(Barreiras[categoria]) RETURN IF(NOT ISBLANK(c), CALCULATE(MAX(Barreiras[proporcao]), Barreiras[dimensao] = "OCUPAÇÃO", Barreiras[grupo] = "Ocupado", Barreiras[passa_regra] = TRUE()))', P),
    ("Definição", "SELECTEDVALUE(Barreiras[definicao])", None),
    ("Cor barra T4", f'IF(SELECTEDVALUE(Barreiras[categoria]) = "Só não conhecer ou não saber usar", "{DESTAQUE}", "{NEBLINA}")', None),
    ("T4 fato idade", 'VAR a = CALCULATE(MAX(Barreiras[proporcao]), REMOVEFILTERS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[grupo] = "De 60 anos ou mais", Barreiras[indicador] = "div_so_treinaveis") VAR b = CALCULATE(MAX(Barreiras[proporcao]), REMOVEFILTERS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[grupo] = "De 25 a 34 anos", Barreiras[indicador] = "div_so_treinaveis") RETURN IF(ISBLANK(a) || ISBLANK(b), "—", FORMAT(a, "0") & "% × " & FORMAT(b, "0") & "%")', None),
    # dica por idade: fora da regra devolve 0 e o formato dinâmico escreve "amostra insuficiente" no lugar da barra
    ("Só não conhecer ou não saber usar", 'VAR f = SELECTEDVALUE(Barreiras[faixa]) VAR v = CALCULATE(MAX(Barreiras[proporcao]), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_treinaveis") VAR ok = CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_treinaveis", Barreiras[passa_regra] = TRUE()) > 0 RETURN IF(ISBLANK(f) || ISBLANK(v), BLANK(), IF(ok, v, 0))', None, 'IF(CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_treinaveis", Barreiras[passa_regra] = TRUE()) > 0, "0.0""%""", """amostra insuficiente""")'),
    ("Só falta de interesse", 'VAR f = SELECTEDVALUE(Barreiras[faixa]) VAR v = CALCULATE(MAX(Barreiras[proporcao]), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_falta_interesse") VAR ok = CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_falta_interesse", Barreiras[passa_regra] = TRUE()) > 0 RETURN IF(ISBLANK(f) || ISBLANK(v), BLANK(), IF(ok, v, 0))', None, 'IF(CALCULATE(COUNTROWS(Barreiras), Barreiras[dimensao] = "FAIXA ETÁRIA", Barreiras[indicador] = "div_so_falta_interesse", Barreiras[passa_regra] = TRUE()) > 0, "0.0""%""", """amostra insuficiente""")'),
    # ---------- tela 5 (Empresas): o eixo vem do parâmetro de campo; a linha de outro recorte fica vazia
    ("Uso de IA em 2025",
     "VAR ok = NOT ISBLANK(SELECTEDVALUE(Empresas[Setor])) || NOT ISBLANK(SELECTEDVALUE(Empresas[Porte])) || NOT ISBLANK(SELECTEDVALUE(Empresas[Região])) "
     "RETURN IF(ok, MAX(Empresas[p_2025]))", None,
     # rótulo da barra: % de 2025 e, ao lado, a variação desde 2024 com a margem (texto já em português no mart)
     '"0.0""%    " & SUBSTITUTE(SELECTEDVALUE(Empresas[variacao_texto]), """", "") & """"'),
    ("Em 2024", "IF(NOT ISBLANK(SELECTEDVALUE(Empresas[rotulo])), MAX(Empresas[p_2024]))", P),
    ("Margem em 2025", "IF(NOT ISBLANK(SELECTEDVALUE(Empresas[rotulo])), MAX(Empresas[m_2025]))", '"±"0.0'),
    ("Empresas na amostra em 2025", "IF(NOT ISBLANK(SELECTEDVALUE(Empresas[rotulo])), MAX(Empresas[n_2025]))", "#,0"),
    ("Composição", 'IF(SELECTEDVALUE(Empresas[rotulo]) = "Serviços (3 setores)", "Transporte 16,5%; imobiliárias, profissionais e administrativas 24,3%; artes e outros serviços 18,7% (dado publicado pelo Cetic, 2025).")', None),
    # roxo: a maior barra de cada recorte (setor, porte e região), como o Pedro marcou à mão
    ("Cor barra T5", f'IF(SELECTEDVALUE(Empresas[rotulo]) IN {{"Informação e comunicação", "250 pessoas ou mais", "Norte"}}, "{DESTAQUE}", "{NEBLINA}")', None),
    # variação conclusiva (inclusive Construção, no limite) em roxo; dentro da margem em malva (cores de texto, passam na regra)
    ("Cor rótulo T5", f'IF(SELECTEDVALUE(Empresas[status_variacao]) = "dentro da margem", "{cor_de_texto(TINTA2)}", "{cor_de_texto(DESTAQUE)}")', None),
]

SM.joinpath("tables").mkdir(parents=True, exist_ok=True)
for f in SM.joinpath("tables").glob("*.tmdl"):
    f.unlink()
tabelas = {
    "Mundo": tmdl_tabela("Mundo", mundo_cols, mundo_m),
    "Efeitos": tmdl_tabela("Efeitos", ef_cols, ef_m),
    "Barreiras": tmdl_tabela("Barreiras", bar_cols, bar_m),
    "Empresas": tmdl_tabela("Empresas", emp_cols, emp_m),
    "Recorte": RECORTE_TMDL,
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

# o Recorte é tabela calculada (DAX), não consulta: fica fora da ordem do Power Query
ordem = ["PastaDados"] + [t for t in tabelas if t != "Recorte"]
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
vagas = {}  # id -> camadas reservadas (o indicador "x de 6" saiu, mas a numeração de camadas do Desktop ficou)


def add(pagina, nome, x, y, w, h, visual, extra_container=None):
    lista = paginas.setdefault(pagina, [])
    vco = dict(SEM_FUNDO)
    if extra_container:
        vco.update(extra_container)
    visual["visualContainerObjects"] = vco
    ordem = (len(lista) + vagas.get(pagina, 0)) * 100
    pos = {"x": x, "y": y, "z": ordem, "width": w, "height": h, "tabOrder": ordem}
    pos.update(POSICAO_MANUAL.get(nome, {}))
    lista.append({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.8.0/schema.json",
                  "name": nome, "position": pos, "visual": visual})


def texto(pagina, nome, x, y, w, h, runs, alinhar="left", fixo=False):
    """runs: lista de (texto, tamanho_pt, cor, negrito[, url]) num parágrafo; use None para quebrar parágrafo."""
    pars, atual = [], []
    for r in runs + [None]:
        if r is None:
            if atual:
                pars.append({"textRuns": atual, "horizontalTextAlignment": alinhar})
            atual = []
            continue
        t, tam, c, neg = r[:4]
        # regra de cor de texto; o quadrado de legenda (■) é marca, não texto
        if t.replace("■", "").strip():
            cor_de_texto(c, t)
        estilo = {"fontFamily": "Segoe UI", "fontSize": f"{tam}pt", "color": c}
        if neg:
            estilo["fontWeight"] = "bold"
        run = {"value": t, "textStyle": estilo}
        if len(r) > 4:
            run["url"] = r[4]
        atual.append(run)
    maior = max(r[1] for r in runs if r is not None)
    if not fixo:  # fixo=True: altura conferida à mão no Desktop, sem barra de rolagem
        h = max(h, int(16 + maior * 1.58) + 2)  # evita barra de rolagem (aviso do validador)
    add(pagina, nome, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": pars}}]}})


def titulo_dinamico(pagina, nome, x, y, w, h, nome_medida, tam, c, neg=True):
    """Texto ligado a uma medida: forma sem preenchimento com o título vindo da medida."""
    cor_de_texto(c, nome)
    add(pagina, nome, x, y, w, h,
        {"visualType": "shape", "objects": {"fill": [{"properties": {"show": L("false")}}],
                                            "outline": [{"properties": {"show": L("false")}}]}},
        {"title": [{"properties": {"show": L("true"), "text": {"expr": medida(nome_medida)}, "fontColor": cor(c),
                                   "fontSize": L(f"{tam}D"), "bold": L("true" if neg else "false"),
                                   "alignment": L("'left'"), "titleWrap": L("true"), "fontFamily": L(FONTE_TEXTO)}}]})


def filete(pagina, nome, x, y, w, h=2, c=FILETE):
    add(pagina, nome, x, y, w, h,
        # a cor da forma só vale com o seletor "default"; sem ele, a forma usa a 1ª cor do tema (roxo)
        {"visualType": "shape", "objects": {"fill": [{"properties": {"show": L("true"), "fillColor": cor(c), "transparency": L("0D")},
                                                      "selector": {"id": "default"}}],
                                            "outline": [{"properties": {"show": L("false")}}]}})


def cartao(pagina, nome, x, y, w, h, nome_medida, tam, c, dica_pagina=None):
    extra = None
    if dica_pagina:
        extra = {"visualTooltip": [{"properties": {"show": L("true"), "type": L("'Canvas'"), "section": L(f"'{dica_pagina}'")}}]}
    cor_de_texto(c, nome)
    add(pagina, nome, x, y, w, h,
        {"visualType": "card",
         "query": {"queryState": {"Values": {"projections": [proj(medida(nome_medida))]}}},
         "objects": {"labels": [{"properties": {"color": cor(c), "fontSize": L(f"{tam}D"), "fontFamily": L(FONTE_NUMERO)}}],
                     "categoryLabels": [{"properties": {"show": L("false")}}]}}, extra)


def barras(pagina, nome, x, y, w, h, cat, valor, cor_medida, dicas=(), ordenar_por=None, desc=False,
           cor_rotulo=None, parametro=None, tam_eixo=T_EIXO, destaques=()):
    """Gráfico de barras horizontais. cat: um campo, ou a lista de campos de um parâmetro de campo
    (então `parametro` é a coluna visível do parâmetro). cor_rotulo: medida com a cor de cada rótulo.
    destaques: (entidade, coluna, valor, cor) que pintam uma barra por cima da medida de cor."""
    campos = cat if isinstance(cat, list) else [cat]
    categoria = {"projections": [proj(c) for c in campos]}
    if parametro is not None:
        categoria["fieldParameters"] = [{"parameterExpr": parametro, "index": 0, "length": len(campos)}]
    qs = {"queryState": {"Category": categoria, "Y": {"projections": [proj(medida(valor))]}}}
    if dicas:
        qs["queryState"]["Tooltips"] = {"projections": [proj(medida(d)) for d in dicas]}
    if ordenar_por is not None:
        qs["sortDefinition"] = {"sort": [{"field": ordenar_por, "direction": "Descending" if desc else "Ascending"}], "isDefaultSort": True}
    rotulos = [{"properties": {"show": L("true"), "color": cor(TINTA), "fontSize": L(f"{T_DADOS}D")}}]
    if cor_rotulo:  # a cor vem da medida; sem cor fixa no item geral (como o Desktop grava)
        del rotulos[0]["properties"]["color"]
        rotulos.append({"properties": {"color": {"solid": {"color": {"expr": medida(cor_rotulo)}}}},
                        "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}})
    pontos = [{"properties": {"fill": {"solid": {"color": {"expr": medida(cor_medida)}}}},
               "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
    for ent, col, val, c in destaques:
        assert c.upper() != CORAL, f"coral só na barra Mundo da tela 2 (medida Cor Mundo), não em {nome}"
        pontos.append({"properties": {"fill": cor(c)},
                       "selector": {"data": [{"scopeId": {"Comparison": {
                           "ComparisonKind": 0, "Left": coluna(ent, col), "Right": {"Literal": {"Value": f"'{val}'"}}}}}]}})
    add(pagina, nome, x, y, w, h,
        {"visualType": "barChart", "query": qs,
         "objects": {
             "dataPoint": pontos,
             "labels": rotulos,
             "categoryAxis": [{"properties": {"show": L("true"), "labelColor": cor(TINTA), "fontSize": L(f"{tam_eixo}D"), "showAxisTitle": L("false")}}],
             "valueAxis": [{"properties": {"show": L("false"), "gridlineShow": L("false"), "showAxisTitle": L("false")}}],
             "legend": [{"properties": {"show": L("false")}}]}})


def segmentador(pagina, nome, x, y, w, h, tabela, col, padrao):
    """Segmentador de botões, seleção única, começando em `padrao`."""
    add(pagina, nome, x, y, w, h,
        {"visualType": "slicer",
         "query": {"queryState": {"Values": {"projections": [dict(proj(coluna(tabela, col)), active=True)]}}},
         "objects": {"data": [{"properties": {"mode": L("'Basic'")}}],
                     "selection": [{"properties": {"singleSelect": L("true"), "strictSingleSelect": L("true")}}],
                     "general": [{"properties": {"orientation": L("1D"), "filter": {"filter": {
                         "Version": 2, "From": [{"Name": "s", "Entity": tabela, "Type": 0}],
                         "Where": [{"Condition": {"In": {
                             "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": col}}],
                             "Values": [[{"Literal": {"Value": f"'{padrao}'"}}]]}}}]}}}}],
                     "header": [{"properties": {"show": L("false")}}],
                     "items": [{"properties": {"fontColor": cor(TINTA), "textSize": L(f"{T_EIXO}D"), "background": cor(PLANO)}}]}})


def link_pagina(pagina, nome, x, y, w, h, destino, dica):
    """Botão transparente sobre uma área: um clique leva à página `destino`."""
    add(pagina, nome, x, y, w, h,
        {"visualType": "actionButton",
         "objects": {"icon": [{"properties": {"show": L("false")}}],
                     "text": [{"properties": {"show": L("false")}}],
                     "shape": [{"properties": {"tileShape": L("'rectangle'")}, "selector": {"id": "default"}}],
                     "fill": [{"properties": {"show": L("false")}}],
                     "outline": [{"properties": {"show": L("false")}}]}},
        {"visualLink": [{"properties": {"show": L("true"), "type": L("'PageNavigation'"), "navigationSection": L(f"'{destino}'"),
                                        "tooltip": L(f"'{dica}'")}}]})


FOLGA_BOTAO = 10  # espaço entre o texto alinhado à direita e a borda do botão (conferido no print)


def botao_proxima(pagina, nome, rotulo, destino, url=None, x=1560, w=303):
    """Link "→" do rodapé: vai para a página `destino` ou, com `url`, abre o endereço."""
    acao = {"show": L("true"), "type": L("'WebUrl'"), "webUrl": L(f"'{url}'")} if url else \
           {"show": L("true"), "type": L("'PageNavigation'"), "navigationSection": L(f"'{destino}'")}
    add(pagina, nome, x, 1008, w, 54,
        {"visualType": "actionButton",
         "objects": {"icon": [{"properties": {"show": L("false")}}],
                     # duas entradas: "show" sem seletor e o estilo com seletor; numa só, o texto não aparece
                     "text": [{"properties": {"show": L("true")}},
                              {"properties": {"text": L(f"'{rotulo}'"), "fontColor": cor(DESTAQUE),
                                              "fontSize": L("16D"), "bold": L("true"), "horizontalAlignment": L("'right'")},
                               "selector": {"id": "default"}}],
                     "shape": [{"properties": {"tileShape": L("'rectangle'")}, "selector": {"id": "default"}}],
                     "fill": [{"properties": {"show": L("false")}}],
                     "outline": [{"properties": {"show": L("false")}}]}},
        {"visualLink": [{"properties": acao}]})
    # sublinhado em pêssego sob o texto (o botão não tem sublinhado com cor própria)
    larg = largura_texto(rotulo, 16)
    filete(pagina, f"{nome}_sub", x + w - FOLGA_BOTAO - larg, 1050, larg, 3, PESSEGO)


def moldura(p, n, l1, l2, sub, rodape, proxima, link=None, tam_sub=T_SUB):
    """Título em duas linhas, subtítulo, filetes e rodapé-ponte (link: URL do rodapé, se houver)."""
    texto(p, f"{p}_titulo1", 45, 25, 1830, 60, [(l1, 28, TINTA, True)])
    texto(p, f"{p}_titulo2", 45, 87, 1830, 60, [(l2, 28, DESTAQUE, True)])
    texto(p, f"{p}_subtitulo", 45, 150, 1830, 38, [(sub, tam_sub, TINTA2, False)], fixo=True)
    vagas[p] = vagas.get(p, 0) + 1  # camada do antigo indicador "x de 6"
    filete(p, f"{p}_filete_topo", 57, 284, 1806)
    filete(p, f"{p}_filete_rodape", 57, 998, 1806)
    texto(p, f"{p}_rodape", 45, 1012, 1450 if not link else 700, 50, [(rodape, 16, TINTA, True)])
    if proxima:
        botao_proxima(p, f"{p}_proxima", f"{proxima[0]}  →", proxima[1])
    if link:  # link externo no mesmo estilo dos links "→"
        botao_proxima(p, f"{p}_link", f"{link[0]}  →", None, url=link[1], x=1163, w=700)


def rotulo(p, nome, x, y, txt, w=520, tam=T_ROT):
    texto(p, nome, x, y, w, 36, [(txt, tam, TINTA, True)], fixo=True)


def aviso(p, nome, x, y, h, txt):
    """Linha curta de aviso (fonte, licença, ressalva) no pé da coluna esquerda, em malva."""
    texto(p, nome, x, y, 545, h, [(txt, T_NOTA, TINTA2, False)], fixo=True)


FONTE_TIC = "Fonte: dados de TIC Domicílios 2025, Cetic.br/NIC.br (CC BY 4.0). Cálculos de Pedro Christo Reis. Margens com 200 pesos de réplica."
FONTE_EMP = ("Fonte: dados de TIC Empresas 2024 e 2025, Cetic.br/NIC.br (CC BY 4.0), arquivo tic_empresas_{ano}_pós_cec_base_de_microdados.zip. "
             "Cálculos de Pedro Christo Reis. Margens com 200 pesos de réplica.")
FONTE_MS = "Fonte: Microsoft AI Diffusion Report, atualização do 2º trimestre de 2026 (licença MIT). Cálculos de Pedro Christo Reis."

# ---------------------------------------------------------------- tela 1 · Introdução
p = "tela1"
moldura(p, 1, "Em um ano, o uso de IA cresceu no Brasil", "entre as pessoas e nas empresas.",
        "Cada número na sua fonte: as duas medem coisas diferentes e não se comparam entre si.",
        "Primeiro, o Brasil no mundo: onde estamos?", ("Mundo", "tela2"), tam_sub=T_SUB1)
for i, (rot, num, txt, ress) in enumerate([
        ("PESSOAS · MICROSOFT", "15,6% → 20,2%", "das pessoas de 15 a 64 anos usaram IA, de meados de 2025 a meados de 2026.",
         "Estimativa da Microsoft a partir do uso dos seus produtos (telemetria), não de pesquisa: não tem margem de erro."),
        ("EMPRESAS · TIC EMPRESAS", "12,9% → 17,5%", "usaram IA, de 2024 a 2025 (+4,5 pontos, ±2,3).",
         f"{H9}. Pesquisa amostral (n = 4.171 empresas em 2025).")]):
    x = 57 + i * 600
    rotulo(p, f"t1_rot{i}", x, 315, rot)
    texto(p, f"t1_num{i}", x, 360, 560, 90, [(num, 44, DESTAQUE, True)])
    texto(p, f"t1_txt{i}", x, 460, 520, 60, [(txt, T_CORPO, TINTA, False)])
    # a 16pt a ressalva ocupa 3 linhas: 60px cortavam a última (barra de rolagem no print de 12/12/2026)
    texto(p, f"t1_ress{i}", x, 540, 520, 95, [(ress, T_RESSALVA, TINTA2, False)], fixo=True)
filete(p, "t1_vert1", 627, 324, 2, 300)
filete(p, "t1_f1", 57, 650, 1140)
rotulo(p, "t1_comp_rot", 57, 672, "POR QUE NÃO COMPARAR OS DOIS", w=1100)
texto(p, "t1_comp", 57, 712, 1140, 85, [(  # 85px: duas linhas a 18pt sem barra de rolagem
    "Um mede pessoas por telemetria; o outro, empresas por entrevista, com uma pergunta feita só a quem tem área ou "
    "especialista de TI. Os dois crescem, mas um número não é \"maior\" que o outro.", T_MEDIO, TINTA, False)], fixo=True)
texto(p, "t1_fonte", 57, 905, 1140, 70, [(FONTE_MS, T_NOTA, TINTA2, False), None, (FONTE_EMP, T_NOTA, TINTA2, False)])
filete(p, "t1_vert2", 1240, 324, 2, 640)
texto(p, "t1_resp_rot", 1290, 315, 570, 32, [("O que este painel responde", 16, TINTA, True)])
for i, (num, tit, txt) in enumerate([("2", "Mundo", "o Brasil diante do mundo e da América Latina"),
                                     ("3", "Quem usa", "o que mais pesa entre as pessoas"),
                                     ("4", "Quem não usa", "o que citaram os que não usam"),
                                     ("5", "Empresas", "por setor, porte e região, de 2024 a 2025"),
                                     ("6", "Conclusão", "o que avança e para quem")]):
    y = 375 + i * 100
    texto(p, f"t1_item{num}", 1290, y, 570, 40, [(f"{num}   ", 20, TINTA2, True), (tit, T_CORPO, TINTA, True)])
    texto(p, f"t1_item{num}_txt", 1330, y + 42, 530, 36, [(txt, T_CORPO, TINTA, False)], fixo=True)
    link_pagina(p, f"t1_link{num}", 1285, y - 5, 580, 90, f"tela{num}", f"Ir para a tela {num}: {tit}")

# ---------------------------------------------------------------- tela 2 · Mundo
p = "tela2"
moldura(p, 2, "O Brasil está acima da média mundial,", "mas no meio da América Latina.",
        "Pessoas de 15 a 64 anos que usaram IA, 2º trimestre de 2026 (estimativa da Microsoft por telemetria, sem margem de erro).",
        "E dentro do Brasil: quem usa IA?", ("Quem usa", "tela3"))
rotulo(p, "t2_rot", 57, 315, "BRASIL, 2º TRI. DE 2026")
texto(p, "t2_num", 57, 360, 560, 120, [("20,2%", 66, DESTAQUE, True)])
texto(p, "t2_num_txt", 57, 490, 540, 60, [("contra 18,8% no mundo. Era 15,6% em meados de 2025.", T_CORPO, TINTA, False)])
filete(p, "t2_f1", 57, 590, 519)
rotulo(p, "t2_fatos_rot", 57, 605, "FATOS DE APOIO")
texto(p, "t2_fato1", 57, 645, 520, 50, [("58º de 147", 26, TINTA, True)])
texto(p, "t2_fato1_txt", 57, 700, 520, 36, [("economias no ranking mundial", T_CORPO, TINTA, False)], fixo=True)
filete(p, "t2_f2", 57, 745, 519)
texto(p, "t2_fato2", 57, 760, 520, 50, [("20,3% · 20,1%", 26, TINTA, True)])
texto(p, "t2_fato2_txt", 57, 815, 540, 50, [("Equador e El Salvador: o Brasil está praticamente empatado com os dois.", T_CORPO, TINTA, False)])
filete(p, "t2_vert", 643, 324, 2, 572)
texto(p, "t2_graf_rot", 710, 315, 1150, 32, [("América Latina e mundo, 2º trimestre de 2026 (%)", 16, TINTA, True)])
barras(p, "t2_barras", 710, 355, 1110, 525, coluna("Mundo", "economia_pt"), "Uso de IA no 2º tri. de 2026", "Cor Mundo",
       dicas=("Em meados de 2025", "Posição entre 147 economias"), ordenar_por=medida("Uso de IA no 2º tri. de 2026"),
       desc=True, tam_eixo=18)
# a nota embaixo do gráfico saiu no ajuste do Pedro (12/12/2026); a explicação foi para o README, seção Método.
# Ficam na tela, numa linha curta no pé da coluna esquerda, os avisos que não podem sair (aprovados em 12/12/2026).
aviso(p, "t2_aviso", 57.5, 915, 80, "Fonte: Microsoft AI Diffusion Report, 2º tri. de 2026 (licença MIT). "
      "Telemetria, não pesquisa: não se compara com a TIC.")

# ---------------------------------------------------------------- tela 3 · Quem usa
p = "tela3"
moldura(p, 3, "Entre pessoas de perfil parecido,", "escolaridade e idade são o que mais separa quem usa de quem não usa.",
        "Diferença na chance de usar IA, mantendo o resto do perfil igual. Usuários de internet com 16 anos ou mais, 2025 (n = 16.891).",
        "E quem não usa: o que citou?", ("Quem não usa", "tela4"))
rotulo(p, "t3_rot", 57, 315, "CURSO SUPERIOR × MÉDIO")
texto(p, "t3_num", 57, 360, 560, 120, [("+28,0", 66, DESTAQUE, True)])
texto(p, "t3_num_txt", 57, 490, 540, 90, [("pontos na chance de usar IA, entre pessoas de mesma idade, classe, área, região, sexo e cor ou raça.", T_CORPO, TINTA, False)])
filete(p, "t3_f1", 57, 621, 519)
rotulo(p, "t3_ctx_rot", 57, 645, "CONTEXTO")
texto(p, "t3_ctx_num", 57, 685, 520, 59, [("32,5%", 44, TINTA, True)], fixo=True)  # 44pt: ajuste do Pedro
texto(p, "t3_ctx_txt", 57, 740, 540, 80, [("dos usuários de internet usaram IA nos últimos 3 meses (2025, ±2,1; n = 18.045).", T_MEDIO, TINTA, False)])
filete(p, "t3_vert", 643, 324, 2, 572)
texto(p, "t3_graf_rot", 710, 315, 1150, 32, [("Efeitos conclusivos, em pontos percentuais", T_GRANDE, TINTA, True)])
texto(p, "t3_eixo", 710, 360, 1110, 36, [("←  menos uso   |   mais uso  →", T_GRANDE, TINTA2, False)], alinhar="center", fixo=True)
barras(p, "t3_barras", 710, 395, 1110, 480, coluna("Efeitos", "rotulo"), "Efeito", "Cor efeito",
       dicas=("IC inferior", "IC superior", "Sem ajuste"), ordenar_por=medida("Efeito"), desc=True, tam_eixo=18,
       destaques=[("Efeitos", "rotulo", "60 anos ou mais × 25 a 34", DESTAQUE)])  # idade também prova o título
# a nota embaixo do gráfico saiu no ajuste do Pedro (12/12/2026); a explicação foi para o README, seção Método.
# Ficam na tela, numa linha curta no pé da coluna esquerda, os avisos que não podem sair (aprovados em 12/12/2026).
# aviso ~12px abaixo do texto do 32,5% (medido no print); as caixas se sobrepõem pela margem interna, sem efeito visível
aviso(p, "t3_aviso", 57.5, 805, 135, "Associação, não causa. Cor ou raça: sem diferença após o ajuste; sem ajuste, pessoas pretas e "
      "pardas usam menos. Fonte: TIC Domicílios 2025, Cetic.br/NIC.br (CC BY 4.0). Cálculos de Pedro Christo Reis.")

# ---------------------------------------------------------------- tela 4 · Quem não usa
p = "tela4"
moldura(p, 4, "Dois em cada três que não usam citaram não conhecer ou não saber usar.", "Mas só 1 em cada 5 citou apenas isso.",
        "Usuários de internet que não usaram IA nos últimos 3 meses, Brasil, 2025 (n = 13.279). Motivos de múltipla escolha: os números dizem quantos citaram.",
        "E nas empresas, a IA também chega de forma desigual?", ("Empresas", "tela5"))
rotulo(p, "t4_rot", 57, 315, "SÓ NÃO CONHECER OU NÃO SABER USAR")
titulo_dinamico(p, "t4_num", 57, 360, 560, 120, "T4 só conhecer texto", 66, DESTAQUE)  # cartão centralizava o número
texto(p, "t4_num_txt", 57, 480, 540, 80, [("dos que não usam citaram apenas não conhecer ou não saber usar, sem falta de interesse.", T_CORPO, TINTA, False)])
filete(p, "t4_f1", 57, 590, 519)
rotulo(p, "t4_fatos_rot", 57, 605, "FATOS DE APOIO")
titulo_dinamico(p, "t4_fato1", 57, 640, 200, 56, "T4 algum texto", 26, TINTA)  # cartão mostrava ponto decimal
texto(p, "t4_fato1_txt", 262, 640, 330, 56, [("citaram não conhecer ou não saber usar", T_CORPO, TINTA, False)])
filete(p, "t4_f2", 57, 708, 519)
titulo_dinamico(p, "t4_fato2", 57, 718, 200, 56, "T4 privacidade texto", 26, TINTA)
texto(p, "t4_fato2_txt", 262, 718, 330, 56, [("citaram preocupação com segurança ou privacidade", T_CORPO, TINTA, False)])
filete(p, "t4_f3", 57, 786, 519)
cartao(p, "t4_fato3", 45, 796, 260, 56, "T4 fato idade", 24, TINTA, dica_pagina="dicaidade")
texto(p, "t4_fato3_txt", 57, 855, 540, 70, [("citaram só isso: 60 anos ou mais × 25 a 34 (todos que não usam; passe o mouse para ver por idade)", T_CORPO, TINTA, False)])
filete(p, "t4_vert", 643, 324, 2, 572)
texto(p, "t4_graf_rot", 710, 315, 1150, 32, [("Quem não usa, dividido pelo que citou (cada pessoa em um grupo; soma 100%)", T_GRANDE, TINTA, True)])
barras(p, "t4_barras", 710, 370, 1110, 500, coluna("Barreiras", "categoria"), "Barreira %", "Cor barra T4",
       dicas=("Margem de erro", "Entre quem trabalha", "Definição"), ordenar_por=coluna("Barreiras", "categoria"), tam_eixo=20)
# a nota embaixo do gráfico saiu no ajuste do Pedro (12/12/2026); a explicação foi para o README, seção Método
aviso(p, "t4_aviso", 57.5, 920, 75, "Fonte: TIC Domicílios 2025, Cetic.br/NIC.br (CC BY 4.0). Cálculos de Pedro Christo Reis.")

# ---------------------------------------------------------------- tela 5 · Empresas
p = "tela5"
moldura(p, 5, "Em um ano, o uso de IA nas empresas subiu de 12,9% para 17,5%.", "É maior nas grandes e em Informação e comunicação.",
        f"{H9}. Brasil, 2024 e 2025 (n = 4.449 e 4.171).",
        "O que tudo isso diz sobre onde o Brasil está?", ("Conclusão", "tela6"))
segmentador(p, "t5_seg", 57, 208, 360, 50, "Recorte", "Recorte", "Setor")
texto(p, "t5_seg_txt", 425, 215, 600, 36, [("← seletor: troca o recorte do gráfico", T_RESSALVA, TINTA2, False)], fixo=True)
rotulo(p, "t5_rot", 57, 315, "EMPRESAS COM 250 PESSOAS OU MAIS")
texto(p, "t5_num", 57, 360, 560, 120, [("49,5%", 66, DESTAQUE, True)])
texto(p, "t5_num_txt", 57, 485, 540, 90, [("usaram IA em 2025 (±3,8).", T_GRANDE, TINTA, False)])
filete(p, "t5_f1", 57, 600, 519)
rotulo(p, "t5_fatos_rot", 57, 615, "FATOS DE APOIO")
texto(p, "t5_fato1", 57, 652, 520, 50, [("14,9%", 26, TINTA, True)])
texto(p, "t5_fato1_txt", 57, 705, 540, 36, [("empresas de 10 a 49 pessoas, 2025 (±1,9)", T_GRANDE, TINTA, False)], fixo=True)
filete(p, "t5_f2", 57, 748, 519)
texto(p, "t5_fato2", 57, 762, 520, 50, [("+4,5 ±2,3", 26, TINTA, True)])
texto(p, "t5_fato2_txt", 57, 815, 540, 36, [("pontos no total, de 2024 a 2025", T_GRANDE, TINTA, False)], fixo=True)
filete(p, "t5_vert", 643, 324, 2, 572)
texto(p, "t5_graf_rot", 710, 315, 1150, 32, [("Uso de IA em 2025 e variação desde 2024, em pontos (± margem)", T_GRANDE, TINTA, True)])
# a legenda de cores e a nota embaixo do gráfico saíram no ajuste do Pedro (12/12/2026); a explicação foi para o README
barras(p, "t5_barras", 710, 390, 1110, 470,
       [coluna("Empresas", "Setor"), coluna("Empresas", "Porte"), coluna("Empresas", "Região")],
       "Uso de IA em 2025", "Cor barra T5", dicas=("Em 2024", "Margem em 2025", "Empresas na amostra em 2025", "Composição"),
       ordenar_por=medida("Uso de IA em 2025"), desc=True, cor_rotulo="Cor rótulo T5",
       parametro=coluna("Recorte", "Recorte"))
aviso(p, "t5_aviso", 57.5, 905, 90, "Roxo: variação maior que a margem. Fonte: TIC Empresas 2024 e 2025, Cetic.br/NIC.br "
      "(CC BY 4.0). Cálculos de Pedro Christo Reis.")

# ---------------------------------------------------------------- tela 6 · Conclusão
p = "tela6"
moldura(p, 6, "Onde há dois momentos para comparar, a IA avança no Brasil.", "E é maior entre quem tem mais escolaridade e nas empresas grandes.",
        "Uma linha por capítulo. Fatos e estimativas vêm das telas anteriores; a síntese no fim é opinião.",
        "Dados, código e método:", None,
        link=("github.com/pedrodalapacha/quem-usa-ia-no-brasil", "https://github.com/pedrodalapacha/quem-usa-ia-no-brasil"))
linhas = [("15,6% → 20,2%", "Mundo · tela 2 · estimativa (telemetria)", "Avança, e acima da média mundial.",
           "Pessoas de 15 a 64 anos, de meados de 2025 a meados de 2026. Mundo: 18,8%. Na América Latina, o Brasil fica no meio."),
          ("+28 / −31", "Pessoas · tela 3 · estimativa (2025)", "Desigual: escolaridade e idade pesam mais.",
           "Pontos na chance de usar IA (superior × médio; 60+ × 25 a 34), com perfis parecidos. A TIC Domicílios tem um só ano "
           "(32,5% em 2025): aqui não dá para dizer se avança."),
          ("12,9% → 17,5%", "Empresas · tela 5 · estimativa", "Avança, e é maior nas grandes.",
           f"{H9}. De 2024 a 2025 (+4,5 ±2,3). 250 pessoas ou mais: 49,5%; Informação e comunicação: 48,8%.")]
for i, (num, rot, tit, txt) in enumerate(linhas):
    y = 315 + i * 160
    texto(p, f"t6_v{i}", 57, y, 560, 60, [(num, 34, DESTAQUE, True)])
    texto(p, f"t6_r{i}", 57, y + 68, 560, 35, [(rot, T_GRANDE, TINTA2, False)], fixo=True)
    texto(p, f"t6_t{i}", 640, y + 2, 1225, 40, [(tit, T_GRANDE, TINTA, True)])
    texto(p, f"t6_x{i}", 640, y + 48, 1225, 70, [(txt, T_MEDIO, TINTA, False)])
    filete(p, f"t6_f{i}", 57, y + 140, 1806)
rotulo(p, "t6_sint_rot", 57, 805, "SÍNTESE (OPINIÃO)")
texto(p, "t6_sint", 57, 840, 1100, 80, [("A IA se espalha rápido, mas alcança mais quem já tem mais escolaridade e as empresas maiores.", 17, TINTA, True)])
rotulo(p, "t6_prox_rot", 1250, 805, "PRÓXIMOS PASSOS", w=610)
texto(p, "t6_prox", 1250, 840, 610, 90, [("Medir o avanço entre pessoas com a próxima TIC Domicílios; modelos de IA mais usados; "
                                           "resposta do Cetic sobre os fatores de variância.", T_RESSALVA, TINTA, False)])
texto(p, "t6_nota", 57, 950, 1800, 36, [("Estimativas com margem de 95%, exceto a Microsoft (telemetria). São associações, não causas.", T_NOTA, TINTA2, False)], fixo=True)  # 14pt como os avisos

# ---------------------------------------------------------------- dica de ferramenta: quem não usa, por idade
p = "dicaidade"
texto(p, "di_tit", 12, 8, 536, 34, [("Por idade, entre todos que não usam (16 anos ou mais)", 12, TINTA, True)])
# rótulos das séries: quadrado na cor da barra e nome em tinta (a Neblina não tem contraste para texto)
texto(p, "di_chave", 12, 42, 536, 30, [("■ ", 13, DESTAQUE, True), ("Só não conhecer ou não saber usar", 11, TINTA, True),
                                       ("    ■ ", 13, NEBLINA, True), ("Só falta de interesse", 11, TINTA, True)])
add(p, "di_barras", 12, 74, 536, 370,
    {"visualType": "clusteredBarChart",
     "query": {"queryState": {"Category": {"projections": [proj(coluna("Barreiras", "faixa"))]},
                              "Y": {"projections": [proj(medida("Só não conhecer ou não saber usar")), proj(medida("Só falta de interesse"))]}},
               "sortDefinition": {"sort": [{"field": coluna("Barreiras", "faixa"), "direction": "Ascending"}], "isDefaultSort": True}},
     "objects": {"dataPoint": [{"properties": {"fill": cor(DESTAQUE)}, "selector": {"metadata": "Medidas.Só não conhecer ou não saber usar"}},
                               {"properties": {"fill": cor(NEBLINA)}, "selector": {"metadata": "Medidas.Só falta de interesse"}}],
                 "labels": [{"properties": {"show": L("true"), "color": cor(TINTA), "fontSize": L("10D")}}],
                 "categoryAxis": [{"properties": {"show": L("true"), "labelColor": cor(TINTA), "fontSize": L("10D"), "showAxisTitle": L("false")}}],
                 "valueAxis": [{"properties": {"show": L("false"), "gridlineShow": L("false")}}],
                 "legend": [{"properties": {"show": L("false")}}]}})
texto(p, "di_nota", 12, 448, 536, 40, [("* Uma das barras tem amostra insuficiente: o grupo não passa na regra (n ≥ 300 e margem ≤ ±7,5 pontos).", 9, TINTA2, False)])

# =====================================================================
# Gravação do relatório
# =====================================================================
paginas_def = {"tela1": ("1 · Introdução", 1920, 1080), "tela2": ("2 · Mundo", 1920, 1080), "tela3": ("3 · Quem usa", 1920, 1080),
               "tela4": ("4 · Quem não usa", 1920, 1080), "tela5": ("5 · Empresas", 1920, 1080), "tela6": ("6 · Conclusão", 1920, 1080),
               "dicaidade": ("Dica: quem não usa, por idade", 560, 500)}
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
        conteudo = json.dumps(v, ensure_ascii=False, indent=2)
        # regra: coral só na barra "Mundo" da tela 2, e ela vem da medida "Cor Mundo", nunca de um visual
        assert CORAL.lower() not in conteudo.lower(), f"coral fora da barra Mundo: {pid}/{v['name']}"
        (vd / "visual.json").write_text(conteudo, encoding="utf-8")
(pg / "pages.json").write_text(json.dumps({
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
    "pageOrder": list(paginas_def), "activePageName": "tela1"}, ensure_ascii=False, indent=2), encoding="utf-8")

# Tema Ipê (paleta quente)
tema = {
    "name": "",  # preenchido abaixo: igual ao nome do arquivo
    "dataColors": [DESTAQUE, NEBLINA, TINTA2, "#C9C5DA", TINTA],
    "background": PLANO, "foreground": TINTA, "tableAccent": DESTAQUE,
    "textClasses": {
        "title": {"fontFace": "Segoe UI", "color": TINTA, "fontSize": T_CORPO},
        "header": {"fontFace": "Segoe UI", "color": TINTA2, "fontSize": T_ROT},
        "label": {"fontFace": "Segoe UI", "color": TINTA, "fontSize": T_CORPO},
        "callout": {"fontFace": "Segoe UI", "color": TINTA, "fontSize": 28},
    },
    "visualStyles": {
        "*": {"*": {"background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}]}},
        "page": {"*": {"background": [{"color": {"solid": {"color": PLANO}}, "transparency": 0}],
                       "outspace": [{"color": {"solid": {"color": PLANO}}, "transparency": 0}]}},
        # padrões dos gráficos e do seletor (os visuais gerados também trazem esses valores explícitos)
        "barChart": {"*": {"categoryAxis": [{"fontSize": T_EIXO, "labelColor": {"solid": {"color": TINTA}}}],
                           "labels": [{"fontSize": T_DADOS, "color": {"solid": {"color": TINTA}}}]}},
        "slicer": {"*": {"items": [{"textSize": T_EIXO, "fontColor": {"solid": {"color": TINTA}}, "background": {"solid": {"color": PLANO}}}]}},
        "textbox": {"*": {"text": [{"fontSize": T_CORPO}]}},
    },
}
rr = RP / "StaticResources" / "RegisteredResources"
rr.mkdir(parents=True, exist_ok=True)
# nome do arquivo = "name" do tema = referência no report.json; o sufixo vem do conteúdo,
# então muda a cada edição e o Desktop não usa um tema antigo do cache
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
