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

**Próximo passo:** aprovar o cronograma revisado da Fase 1.
