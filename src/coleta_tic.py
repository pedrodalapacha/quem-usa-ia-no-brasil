"""
Coleta da TIC Domicílios 2025 (indivíduos v1.1), da TIC Empresas 2024 e 2025 — Cetic.br/NIC.br —
e do Microsoft AI Diffusion Report (atualização do 2º trimestre de 2026)

Pergunta que este script responde:
    Como obter, sem intervenção manual, exatamente os mesmos arquivos usados no projeto?

Fontes (licença CC BY 4.0):
    - TIC Domicílios 2025, microdados de indivíduos v1.1.
      Página: https://cetic.br/pt/arquivos/domicilios/2025/individuos/
    - TIC Empresas 2024 e 2025, tabelas v1.0 e base por empresa v1.0
      (arquivo tic_empresas_{ano}_pós_cec_base_de_microdados.zip).
      Página: https://cetic.br/pt/arquivos/empresas/
    - Microsoft AI Diffusion Report, licença MIT: CSV por país e relatório do 2º trimestre de 2026
      (PDF, de onde vem o valor do mundo, 18,8%, que não está no CSV).
      Repositório: https://github.com/microsoft/ai-diffusion-report (endereços fixos no commit 507c316).

O que faz, em passos:
    TIC Domicílios (data/raw/tic_domicilios_2025/):
    1. Baixa microdados (CSV), dicionário (XLSX), tabelas publicadas (ZIP) e relatório metodológico (PDF).
    2. Confere o tamanho e o hash SHA-256 do CSV contra os da versão v1.1 usada no projeto.
    3. Extrai as tabelas publicadas para tabelas/.
    TIC Empresas (data/raw/tic_empresas_2024/ e data/raw/tic_empresas_2025/):
    4. Baixa as tabelas publicadas (ZIP), a base por empresa (ZIP), o questionário e o relatório
       metodológico (PDF), e confere o SHA-256 de CADA arquivo (todos são v1.0, fixos).
    5. Extrai as tabelas para tabelas/ e, da base por empresa, só o CSV, o dicionário e as
       tabelas XLSX para pos_cec/, com nomes sem acento.
    Microsoft (data/raw/microsoft_ai_diffusion/):
    6. Baixa o CSV por país e o relatório do 2º trimestre de 2026, e confere o SHA-256 de cada um.
    Em todas as fontes:
    7. Grava manifesto.json com a data de download ("dados de"), o tamanho
       e o hash SHA-256 de cada arquivo, para provar que a base não mudou.

Premissas e limitações:
    - Os endereços são os das versões usadas no projeto. Se o Cetic publicar outra
      versão, o hash muda: o script para com erro em vez de seguir com outra base sem avisar.
    - Arquivos que já existem não são baixados de novo (use --forcar para baixar).
    - A base por empresa é o arquivo tic_empresas_{ano}_pós_cec_base_de_microdados.zip; o projeto
      cita o nome exato e não interpreta a sigla. Nela, porte e mercado vêm do cadastro, e três
      mercados (transporte; imobiliárias, profissionais e administrativas; artes e outros
      serviços) estão agrupados em "Serviços".

Uso:
    python src/coleta_tic.py                    # baixa só o que falta, das duas pesquisas
    python src/coleta_tic.py --base empresas    # só a TIC Empresas
    python src/coleta_tic.py --base microsoft   # só o Microsoft AI Diffusion
    python src/coleta_tic.py --forcar           # baixa tudo de novo
"""

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

# Pasta de destino, relativa à raiz do projeto (este arquivo fica em src/)
RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "data" / "raw" / "tic_domicilios_2025"

BASE_URL = "https://cetic.br/media/microdados"

# --- TIC Domicílios 2025 -------------------------------------------------------------
# Nome local -> endereço de origem
ARQUIVOS = {
    "tic_domicilios_2025_individuos_v1.1.csv":
        f"{BASE_URL}/1131/tic_domicilios_2025_individuos_base_de_microdados_v1.1.csv",
    "dicionario_v1.1.xlsx":
        f"{BASE_URL}/1130/tic_domicilios_2025_individuos_dicionario_de_variaveis_v1.1.xlsx",
    "tabelas_xlsx_v1.0.zip":
        f"{BASE_URL}/986/tic_domicilios_2025_individuos_tabelas_xlsx_v1.0.zip",
    "relatorio_metodologico_v1.0.pdf":
        f"{BASE_URL}/1026/tic_domicilios_2025_relatorio_metodologico_v1.0.pdf",
}

# Tamanho e hash conhecidos do CSV v1.1 (conferidos em 10/12/2026). Se mudarem, a base mudou.
TAMANHO_CSV_V11 = 45_841_951
SHA256_CSV_V11 = "9039374115042884377c78f00275e0fb896bab82dba41dd977c4d8077e97a469"

# --- TIC Empresas 2024 e 2025 --------------------------------------------------------
# Ano -> {nome local: (endereço de origem, SHA-256 conferido em 11/12/2026)}
# "%C3%B3" é o "ó" de "pós" codificado no endereço.
EMPRESAS = {
    2024: {
        "tabelas_xlsx_v1.0.zip": (
            f"{BASE_URL}/875/tic_empresas_2024_tabela_xlsx_v1.0.zip",
            "7e49870288a0a9c4a2988da952ae8e9ce9cbafbf398fd83c1386424d71bfde66"),
        "pos_cec_base_de_microdados_v1.0.zip": (
            f"{BASE_URL}/907/tic_empresas_2024_p%C3%B3s_cec_base_de_microdados.zip",
            "efe289b01eecc4296bcb64f1b4ee193361c7046ade955a2008b926899b419921"),
        "questionario_v1.0.pdf": (
            f"{BASE_URL}/872/tic_empresas_2024_questionario_v1.0.pdf",
            "b4dc901bf89423a4391ce1b0fe06296a23e6f120ef860db127a350ace775f87d"),
        "relatorio_metodologico_v1.0.pdf": (
            f"{BASE_URL}/874/tic_empresas_2024_relatorio_metodologico_v1.0.pdf",
            "95d8249ddc26290da5968d268f3897b23d9d8c0c22dbd2001b4adb2d5c06c5a2"),
    },
    2025: {
        "tabelas_xlsx_v1.0.zip": (
            f"{BASE_URL}/1039/tic_empresas_2025_tabelas_xlsx_v1.0.zip",
            "09a8c1290734b7d57f8a1d4fd304d6b0d96edbe006ec00aa087b9024bb1da086"),
        "pos_cec_base_de_microdados_v1.0.zip": (
            f"{BASE_URL}/1037/tic_empresas_2025_p%C3%B3s_cec_base_de_microdados.zip",
            "578cbe2df0f607753dc27e185360866dbb4f73776d3a49d597ac94eeb59fad16"),
        "questionario_v1.0.pdf": (
            f"{BASE_URL}/1040/tic_empresas_2025_questionario_v1.0.pdf",
            "3b14fd08b70e0748c92991c57510b7768594233e3739827157d654855c83a0da"),
        "relatorio_metodologico_v1.0.pdf": (
            f"{BASE_URL}/1084/tic_empresas_2025_relatorio_metodologico_v1.0.pdf",
            "16c4f31cd24b9780ec957b11a4343ba2116842505754bfe28f50e33b7bd8ac2d"),
    },
}

# --- Microsoft AI Diffusion Report ---------------------------------------------------
# Endereços presos ao commit 507c316 (21/09/2026, "Add Q2 report and data"): o arquivo não muda
# mesmo se a Microsoft atualizar o repositório. SHA-256 conferido em 11/12/2026.
MS_COMMIT = "507c31611c2af77abf44de43036f3ea1d599c248"
MS_URL = f"https://raw.githubusercontent.com/microsoft/ai-diffusion-report/{MS_COMMIT}"
MICROSOFT = {
    "AI_Diffusion_Q22026_Update.csv": (
        f"{MS_URL}/data/AI_Diffusion_Q22026_Update.csv",
        "4a076d6aded6d8c9e60ddfff8a28476a72bb94e5293ae8feaa40c6bda06bd92a"),
    "Microsoft-AI-Diffusion-Report-2026-Q2.pdf": (
        f"{MS_URL}/reports/Microsoft-AI-Diffusion-Report-2026-Q2.pdf",
        "d9397e9ae9cced6d589ea9616ea34a7ad5d80744bd6d00f728914ca3577a9209"),
}

# Identificação genérica do cliente HTTP (sem dados pessoais)
CABECALHOS = {"User-Agent": "coleta-tic/1.1 (projeto de portfolio)"}


def baixar(url: str, caminho: Path) -> None:
    """Baixa um arquivo em partes, gravando primeiro num .parcial.

    Assim, uma queda no meio do download não deixa um arquivo incompleto
    com o nome final.
    """
    temporario = caminho.with_suffix(caminho.suffix + ".parcial")
    with requests.get(url, headers=CABECALHOS, stream=True, timeout=60) as resposta:
        resposta.raise_for_status()  # para em 404, 500 etc.
        with open(temporario, "wb") as saida:
            for parte in resposta.iter_content(chunk_size=1024 * 1024):
                saida.write(parte)
    temporario.replace(caminho)


def sha256(caminho: Path) -> str:
    """Hash do arquivo: muda se um único byte mudar."""
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def extrair_tabelas(zip_path: Path, pasta: Path) -> list[str]:
    """Extrai o ZIP das tabelas, recusando caminhos que saiam da pasta de destino."""
    pasta.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for membro in z.namelist():
            alvo = (pasta / membro).resolve()
            if not alvo.is_relative_to(pasta.resolve()):
                raise ValueError(f"Caminho suspeito dentro do ZIP: {membro}")
        z.extractall(pasta)
        return z.namelist()


def extrair_pos_cec(zip_path: Path, pasta: Path) -> list[str]:
    """Extrai da base por empresa só o CSV, o dicionário e as tabelas XLSX, com nomes sem acento.

    Os nomes dentro do ZIP têm "pós" e pastas com acento gravados numa codificação que o
    Windows mostra quebrada; por isso cada arquivo é gravado com um nome novo, montado a
    partir do trecho depois de "_cec_" (por exemplo, "base_de_microdados_v1.0.csv").
    Os nomes novos são fixos, então nenhum caminho do ZIP é usado para gravar no disco.
    """
    pasta.mkdir(exist_ok=True)
    gravados = []
    with zipfile.ZipFile(zip_path) as z:
        for membro in z.infolist():
            nome = membro.filename.rsplit("/", 1)[-1]
            achado = re.search(r"_cec_(.+\.(csv|xlsx))$", nome)
            if membro.is_dir() or not achado:
                continue  # pula .ods, .RData, .sav e o .Rhistory
            destino = pasta / achado.group(1)
            destino.write_bytes(z.read(membro))
            gravados.append(destino.name)
    return gravados


def carregar_manifesto(pasta: Path) -> tuple[Path, dict]:
    caminho = pasta / "manifesto.json"
    return caminho, (json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() else {})


def registrar(manifesto: dict, nome: str, url: str, caminho: Path, baixou: bool) -> None:
    """Anota data, tamanho e hash; tamanho e hash sempre recalculados a partir do disco."""
    if baixou:
        manifesto[nome] = {"url": url,
                           "baixado_em": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")}
    manifesto.setdefault(nome, {"url": url, "baixado_em": "desconhecido (baixado antes do script)"})
    manifesto[nome]["bytes"] = caminho.stat().st_size
    manifesto[nome]["sha256"] = sha256(caminho)


def obter(url: str, caminho: Path, forcar: bool) -> bool:
    """Baixa se faltar (ou se --forcar). Devolve True se baixou agora."""
    if caminho.exists() and not forcar:
        print(f"[já existe] {caminho.relative_to(RAIZ)}")
        return False
    print(f"[baixando]  {caminho.relative_to(RAIZ)} ...", flush=True)
    baixar(url, caminho)
    return True


def coletar_domicilios(forcar: bool) -> int:
    DESTINO.mkdir(parents=True, exist_ok=True)
    manifesto_path, manifesto = carregar_manifesto(DESTINO)

    for nome, url in ARQUIVOS.items():
        caminho = DESTINO / nome
        registrar(manifesto, nome, url, caminho, obter(url, caminho, forcar))

    # Conferência: o CSV é mesmo a versão v1.1 usada no projeto? (tamanho e hash)
    csv_info = manifesto["tic_domicilios_2025_individuos_v1.1.csv"]
    if csv_info["bytes"] != TAMANHO_CSV_V11 or csv_info["sha256"] != SHA256_CSV_V11:
        print(f"ERRO: o CSV baixado ({csv_info['bytes']} bytes, sha256 {csv_info['sha256'][:12]}…) "
              f"não é a v1.1 usada no projeto ({TAMANHO_CSV_V11} bytes, sha256 {SHA256_CSV_V11[:12]}…). "
              "A base pode ter mudado no site do Cetic. Confira antes de seguir.", file=sys.stderr)
        return 1
    print("[conferido] CSV idêntico à v1.1 usada no projeto (tamanho e SHA-256)")

    tabelas = extrair_tabelas(DESTINO / "tabelas_xlsx_v1.0.zip", DESTINO / "tabelas")
    print(f"[extraído]  {len(tabelas)} tabelas publicadas em tabelas/")

    manifesto_path.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] manifesto gravado em {manifesto_path.relative_to(RAIZ)}")
    return 0


def coletar_empresas(forcar: bool) -> int:
    erros = 0
    for ano, arquivos in EMPRESAS.items():
        pasta = RAIZ / "data" / "raw" / f"tic_empresas_{ano}"
        pasta.mkdir(parents=True, exist_ok=True)
        manifesto_path, manifesto = carregar_manifesto(pasta)
        erros_antes = erros

        for nome, (url, hash_esperado) in arquivos.items():
            caminho = pasta / nome
            registrar(manifesto, nome, url, caminho, obter(url, caminho, forcar))
            if manifesto[nome]["sha256"] != hash_esperado:
                print(f"ERRO: {ano}/{nome} tem sha256 {manifesto[nome]['sha256'][:12]}…, "
                      f"diferente do usado no projeto ({hash_esperado[:12]}…). "
                      "O arquivo pode ter mudado no site do Cetic. Confira antes de seguir.", file=sys.stderr)
                erros += 1
        if erros > erros_antes:
            continue  # não extrai nem grava manifesto de uma base que não confere

        print(f"[conferido] TIC Empresas {ano}: os {len(arquivos)} arquivos são idênticos aos usados (SHA-256)")
        tabelas = extrair_tabelas(pasta / "tabelas_xlsx_v1.0.zip", pasta / "tabelas")
        pos_cec = extrair_pos_cec(pasta / "pos_cec_base_de_microdados_v1.0.zip", pasta / "pos_cec")
        print(f"[extraído]  {len(tabelas)} tabelas em tabelas/; {len(pos_cec)} arquivos em pos_cec/")

        manifesto_path.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[ok] manifesto gravado em {manifesto_path.relative_to(RAIZ)}")
    return 1 if erros else 0


def coletar_microsoft(forcar: bool) -> int:
    pasta = RAIZ / "data" / "raw" / "microsoft_ai_diffusion"
    pasta.mkdir(parents=True, exist_ok=True)
    manifesto_path, manifesto = carregar_manifesto(pasta)
    erros = 0
    for nome, (url, hash_esperado) in MICROSOFT.items():
        caminho = pasta / nome
        registrar(manifesto, nome, url, caminho, obter(url, caminho, forcar))
        if manifesto[nome]["sha256"] != hash_esperado:
            print(f"ERRO: {nome} tem sha256 {manifesto[nome]['sha256'][:12]}…, diferente do usado "
                  f"no projeto ({hash_esperado[:12]}…). Confira antes de seguir.", file=sys.stderr)
            erros += 1
    if erros:
        return 1
    print(f"[conferido] Microsoft AI Diffusion: os {len(MICROSOFT)} arquivos são idênticos aos usados (SHA-256)")
    manifesto_path.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ok] manifesto gravado em {manifesto_path.relative_to(RAIZ)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Baixa a TIC Domicílios 2025, a TIC Empresas 2024/2025 e o Microsoft AI Diffusion.")
    parser.add_argument("--forcar", action="store_true", help="baixa de novo mesmo se o arquivo existir")
    parser.add_argument("--base", choices=["todas", "domicilios", "empresas", "microsoft"], default="todas",
                        help="qual fonte baixar (padrão: todas)")
    args = parser.parse_args()

    status = 0
    if args.base in ("todas", "domicilios"):
        status |= coletar_domicilios(args.forcar)
    if args.base in ("todas", "empresas"):
        status |= coletar_empresas(args.forcar)
    if args.base in ("todas", "microsoft"):
        status |= coletar_microsoft(args.forcar)
    return status


if __name__ == "__main__":
    sys.exit(main())
