"""
Coleta da TIC Domicílios 2025 (base de indivíduos v1.1) — Cetic.br/NIC.br

Pergunta que este script responde:
    Como obter, sem intervenção manual, exatamente os mesmos arquivos usados no projeto?

Fonte:
    Cetic.br/NIC.br, Pesquisa TIC Domicílios 2025, microdados de indivíduos v1.1.
    Licença CC BY 4.0. Página: https://cetic.br/pt/arquivos/domicilios/2025/individuos/

O que faz, em passos:
    1. Baixa 4 arquivos para data/raw/tic_domicilios_2025/:
       microdados (CSV), dicionário de variáveis (XLSX), tabelas publicadas (ZIP)
       e relatório metodológico (PDF).
    2. Confere o tamanho e o hash SHA-256 do CSV contra os da versão v1.1 usada no projeto.
    3. Extrai as tabelas publicadas para a subpasta tabelas/.
    4. Grava manifesto.json com a data de download ("dados de"), o tamanho
       e o hash SHA-256 de cada arquivo, para provar que a base não mudou.

Premissas e limitações:
    - Os endereços são os da versão v1.1 (publicada em 08/12/2026). Se o Cetic
      lançar uma v1.2, os endereços mudam: o script para com erro em vez de
      baixar outra versão sem avisar.
    - Arquivos que já existem não são baixados de novo (use --forcar para baixar).

Uso:
    python src/coleta_tic.py            # baixa só o que falta
    python src/coleta_tic.py --forcar   # baixa tudo de novo
"""

import argparse
import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

# Pasta de destino, relativa à raiz do projeto (este arquivo fica em src/)
RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "data" / "raw" / "tic_domicilios_2025"

BASE_URL = "https://cetic.br/media/microdados"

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

# Identificação genérica do cliente HTTP (sem dados pessoais)
CABECALHOS = {"User-Agent": "coleta-tic-domicilios/1.0 (projeto de portfolio)"}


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


def main() -> int:
    parser = argparse.ArgumentParser(description="Baixa a TIC Domicílios 2025 (indivíduos v1.1).")
    parser.add_argument("--forcar", action="store_true", help="baixa de novo mesmo se o arquivo existir")
    args = parser.parse_args()

    DESTINO.mkdir(parents=True, exist_ok=True)
    manifesto_path = DESTINO / "manifesto.json"
    manifesto = json.loads(manifesto_path.read_text(encoding="utf-8")) if manifesto_path.exists() else {}

    for nome, url in ARQUIVOS.items():
        caminho = DESTINO / nome
        if caminho.exists() and not args.forcar:
            print(f"[já existe] {nome}")
        else:
            print(f"[baixando]  {nome} ...", flush=True)
            baixar(url, caminho)
            manifesto[nome] = {"url": url,
                               "baixado_em": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")}
        # Tamanho e hash sempre recalculados: confirmam o que está no disco agora
        manifesto.setdefault(nome, {"url": url, "baixado_em": "desconhecido (baixado antes do script)"})
        manifesto[nome]["bytes"] = caminho.stat().st_size
        manifesto[nome]["sha256"] = sha256(caminho)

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


if __name__ == "__main__":
    sys.exit(main())
