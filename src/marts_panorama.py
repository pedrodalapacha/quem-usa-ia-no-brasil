"""
Marts dos capítulos 1 (Mundo) e 3 (Empresas) do painel.

Pergunta que este script responde:
    Quais tabelas pequenas, já prontas para o Power BI, alimentam as telas "Mundo" e "Empresas"?

Entradas (geradas por outros scripts; não estão no repositório):
    - data/raw/microsoft_ai_diffusion/AI_Diffusion_Q22026_Update.csv (src/coleta_tic.py --base microsoft)
    - data/processed/tic_empresas_h9.csv (src/emp_gonogo.py)

Saídas (data/marts/, versionadas: só agregados):
    - microsoft_ai_diffusion.parquet: uma linha por economia (147) mais a linha "Mundo".
      O CSV não traz o mundo; o valor vem da tabela por região do relatório do 2º trimestre
      de 2026 (World: 16,3%, 17,8% e 18,8%), que pondera pela população de 15 a 64 anos.
    - empresas_uso_ia.parquet: uso de IA (indicador H9) por setor, porte e região, 2024 e 2025,
      com a variação e a sua margem. Fonte principal: a base por empresa (arquivo
      tic_empresas_{ano}_pós_cec_base_de_microdados.zip). Os três setores agrupados em "Serviços"
      entram com fonte = "tabelas_publicadas" (dado publicado pelo Cetic, sem reprodução) e só
      aparecem em nota.

Premissas:
    - Variação conclusiva = |diferença| maior que √(m₂₀₂₄² + m₂₀₂₅²) (coluna "cresceu" do emp_gonogo).
    - Construção é marcada "no limite da margem" por decisão de Pedro (11/12/2026): é a variação
      conclusiva mais perto da margem (+5,2 contra ±4,6).
    - Textos com números já vêm formatados em português (vírgula decimal), para o Power BI não
      depender da configuração regional ao montar rótulos.

Uso:
    python src/marts_panorama.py
"""

import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
MARTS = RAIZ / "data" / "marts"

# Tabela por região do relatório do 2º trimestre de 2026: o mundo não está no CSV
MUNDO = {"h1_2025": None, "h2_2025": 16.3, "q1_2026": 17.8, "q2_2026": 18.8}

# América Latina: países de língua espanhola ou portuguesa presentes no arquivo (Jamaica fica fora)
AMERICA_LATINA = {
    "Argentina": "Argentina", "Bolivia": "Bolívia", "Brazil": "Brasil", "Chile": "Chile",
    "Colombia": "Colômbia", "Costa Rica": "Costa Rica", "Cuba": "Cuba",
    "Dominican Republic": "Rep. Dominicana", "Ecuador": "Equador", "El Salvador": "El Salvador",
    "Guatemala": "Guatemala", "Honduras": "Honduras", "Mexico": "México", "Nicaragua": "Nicarágua",
    "Panama": "Panamá", "Paraguay": "Paraguai", "Peru": "Peru", "Uruguay": "Uruguai",
    "Venezuela": "Venezuela",
}

# Rótulos curtos dos recortes da TIC Empresas
ROTULOS = {
    "Indústria de transformação": "Indústria",
    "Construção": "Construção",
    "Comércio, reparação de veículos automotores e motocicletas": "Comércio",
    "Alojamento e alimentação": "Alojamento e alimentação",
    "Informação e comunicação": "Informação e comunicação",
    "Serviços": "Serviços (3 setores)",
    "Transporte, armazenagem e correio": "Transporte",
    "Atividades imobiliárias, atividades profissionais, científicas e técnicas, atividades "
    "administrativas e serviços complementares": "Imobiliárias, profissionais e administrativas",
    "Artes, cultura, esporte e recreação, outras atividades de serviços": "Artes e outros serviços",
    "De 10 a 49 pessoas ocupadas": "10 a 49 pessoas",
    "De 50 a 249 pessoas ocupadas": "50 a 249 pessoas",
    "De 250 pessoas ocupadas ou mais": "250 pessoas ou mais",
}
SERVICOS_AGRUPADOS = {"Transporte", "Imobiliárias, profissionais e administrativas", "Artes e outros serviços"}


def br(x: float, casas: int = 1) -> str:
    """Número com vírgula decimal e sinal de menos tipográfico."""
    return f"{x:.{casas}f}".replace(".", ",").replace("-", "−")


def mart_microsoft() -> pd.DataFrame:
    csv = RAIZ / "data" / "raw" / "microsoft_ai_diffusion" / "AI_Diffusion_Q22026_Update.csv"
    # o arquivo não é todo UTF-8 (registrado no go_no_go.md)
    d = pd.read_csv(csv, encoding="latin-1")
    d.columns = ["economia", "h1_2025", "h2_2025", "q1_2026", "q2_2026"]
    for c in d.columns[1:]:
        d[c] = d[c].str.rstrip("%").astype(float)
    d["posicao_mundo"] = d.q2_2026.rank(ascending=False, method="min").astype("Int64")
    d["america_latina"] = d.economia.isin(AMERICA_LATINA)
    falta = set(AMERICA_LATINA) - set(d.economia)
    if falta:
        raise ValueError(f"Países da América Latina ausentes do CSV: {falta}")
    d["economia_pt"] = d.economia.map(AMERICA_LATINA).fillna(d.economia)
    d["tipo"] = d.economia.map(lambda e: "Brasil" if e == "Brazil" else ("América Latina" if e in AMERICA_LATINA else "Outros"))
    mundo = pd.DataFrame([{"economia": "World", "economia_pt": "Mundo", "tipo": "Mundo", "america_latina": False,
                           "posicao_mundo": pd.NA, **MUNDO}])
    d = pd.concat([d, mundo], ignore_index=True)
    d["posicao_mundo"] = d.posicao_mundo.astype("Int64")
    return d[["economia", "economia_pt", "tipo", "america_latina", "posicao_mundo",
              "h1_2025", "h2_2025", "q1_2026", "q2_2026"]]


def mart_empresas() -> pd.DataFrame:
    h9 = pd.read_csv(RAIZ / "data" / "processed" / "tic_empresas_h9.csv")
    # o rótulo do grupo vem com acento quebrado da planilha; o começo basta para separar
    tipo = h9.grupo.str.upper().str[:4].map({"TOTA": "Total", "PORT": "Porte", "REGI": "Região", "MERC": "Setor"})
    h9 = h9.assign(recorte_tipo=tipo)
    base = h9[h9.fonte == "pos_cec"].copy()
    base["fonte_rotulo"] = "base por empresa"
    tab = h9[(h9.fonte == "tabelas") & h9.recorte.map(ROTULOS).isin(SERVICOS_AGRUPADOS)].copy()
    tab["fonte_rotulo"] = "dado publicado pelo Cetic, sem reprodução"
    d = pd.concat([base, tab], ignore_index=True)
    d["rotulo"] = d.recorte.map(ROTULOS).fillna(d.recorte)
    d["no_limite"] = (d.fonte == "pos_cec") & (d.recorte == "Construção")
    d["status_variacao"] = d.apply(
        lambda l: "no limite da margem" if l.no_limite else ("conclusiva" if l.cresceu else "dentro da margem"), axis=1)
    d["variacao_texto"] = d.apply(
        lambda l: f"{'+' if l.dif > 0 else ''}{br(l.dif)} ±{br(l.m_dif)}"
                  + ("" if l.status_variacao == "conclusiva" else f" · {l.status_variacao}"), axis=1)
    d["fonte"] = d.fonte.map({"pos_cec": "base_por_empresa", "tabelas": "tabelas_publicadas"})
    col = ["fonte", "fonte_rotulo", "recorte_tipo", "recorte", "rotulo", "p_2024", "m_2024", "p_2025", "m_2025",
           "n_2024", "n_2025", "dif", "m_dif", "cresceu", "no_limite", "status_variacao", "variacao_texto"]
    return d[col]


def main() -> int:
    ms = mart_microsoft()
    emp = mart_empresas()
    # conferências dos números que as telas citam
    bra = ms[ms.economia == "Brazil"].iloc[0]
    assert (bra.q2_2026, bra.posicao_mundo) == (20.2, 58), bra
    tot = emp[(emp.recorte_tipo == "Total") & (emp.fonte == "base_por_empresa")].iloc[0]
    assert round(tot.p_2024, 1) == 12.9 and round(tot.p_2025, 1) == 17.5, tot
    assert emp.recorte_tipo.notna().all(), "recorte sem tipo"
    MARTS.mkdir(parents=True, exist_ok=True)
    ms.to_parquet(MARTS / "microsoft_ai_diffusion.parquet", index=False)
    emp.to_parquet(MARTS / "empresas_uso_ia.parquet", index=False)
    print(f"[ok] microsoft_ai_diffusion.parquet: {len(ms)} linhas; empresas_uso_ia.parquet: {len(emp)} linhas")
    print(emp[["fonte", "recorte_tipo", "rotulo", "p_2025", "variacao_texto"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
