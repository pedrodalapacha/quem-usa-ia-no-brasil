# Diário do projeto

## 10/12/2026 — Fase 0 (preparação)

**Feito**
- Estrutura de pastas criada (`data/{raw,processed,marts}`, `docs/img`, `src`, `sql`, `excel`, `notebooks`, `powerbi/fundos`).
- `docs/go_no_go.md` no lugar (renomeado de `docs_go_no_go.md.md`).
- Git iniciado (branch `main`), `.gitignore` excluindo `.venv/`, `data/raw/` e `data/processed/`.
- Ambiente virtual `.venv` com Python 3.14.6; `requirements.txt` com versões fixadas.
- Teste de pronto: `python -c "import duckdb, pandas, statsmodels"` → ok.

**Onde paramos:** Fase 0 concluída.

## 10/12/2026 — Decisão de escopo

- Projeto enxuto: sai a Análise C (vira contexto citado da OIT), a Epoch (vira contexto citado do AI Index) e a Fase 5 entra na Fase 4. Detalhes e motivos em `docs/go_no_go.md`.
- Ficam: Análise A (Microsoft + Banco Mundial), Análise B (TIC Domicílios), Empresas (TIC Empresas × Eurostat). 4 telas; 7 a 8 semanas.
- Ordem: Análise B primeiro, publicada no GitHub assim que pronta.

**Próximo passo:** ~~aprovar o cronograma revisado da Fase 1.~~ Aprovado.

## 10/12/2026 — Fase 1, sessão 1 (TIC Domicílios)

**Feito**
- TIC 2026 ainda em campo → usar 2025 v1.1. Download direto do CSV funciona do computador local (o bloqueio era só do ambiente anterior).
- Baixados CSV, dicionário v1.1, tabelas publicadas e relatório metodológico para `data/raw/tic_domicilios_2025/`.
- Rótulos confirmados; `docs/dicionario_de_dados.md` criado (parte TIC).
- **Correção:** o denominador certo é `C3 == 1`, não `C13A != 99`. Proporções agora batem com a M1 publicada (32,50%).
- Margens: fator 1,3009 na variância reproduz a M1; origem ainda não explicada.
- Consequência: RS não passa na regra (±8,2) → usar Região Sul.

**Onde paramos:** pendentes (1) origem do fator 1,3009; (2) denominador da M2 (finalidade).

**Próximo passo:** decidir sobre o fator (Pedro escrever ao Cetic?) e seguir para a sessão 2 (Microsoft + Banco Mundial).
