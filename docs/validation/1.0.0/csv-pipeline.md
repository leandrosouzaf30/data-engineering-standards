# Cenário A — CSV batch

## Metadados

- **Data:** 2026-12-08
- **Commit base:** `a9991df`
- **Versão do DESF:** 0.7.0
- **Sistema operacional:** WSL2 — Linux 6.18.33.2-microsoft-standard-WSL2 x86_64
- **Versão do Python:** 3.14.4

## Objetivo

Validar o fluxo completo do DESF no exemplo versionado `examples/csv_pipeline`:
validação, quality gates, documentação, geração de CI e execução real do
pipeline.

## Comandos executados no repositório

| Comando | Exit code | Resultado resumido |
|---|---|---|
| `desf validate examples/csv_pipeline` | `0` | Projeto conforme |
| `desf validate examples/csv_pipeline --quality` | `0` | Projeto conforme com `ruff` e `mypy` |
| `desf document examples/csv_pipeline` | `0` | Documentos existentes preservados; relatório de conformidade atualizado |
| `desf ci examples/csv_pipeline` | `0` | Workflow existente preservado |

## Comandos executados em cópia limpa

A cópia foi feita para `/tmp/opencode/desf_phase1/case_a`, com `docs/`,
`.github/` e `data/processed/` removidos, simulando um projeto sem documentação
e sem integração de CI.

| Comando | Exit code | Resultado resumido |
|---|---|---|
| `desf document . --quality` | `0` | Criou `docs/architecture.md`, `docs/getting-started.md` e o relatório de conformidade |
| `desf ci .` | `0` | Criou `.github/workflows/ci.yml` |
| `python -m csv_pipeline.pipeline` | `0` | Processou 5 registros e gerou o resumo |
| `python -m pytest -q` | `0` | 5 testes passando |
| `desf validate . --quality` | `0` | Projeto conforme após a geração |

## Evidências

Relatório de conformidade gerado:

```markdown
# Relatório de Conformidade — csv_pipeline

- Framework: Data Engineering Standards 0.7.0
- Status: Conforme
- Não conformidades: 0
- Quality gates executados: Sim
```

Saída do pipeline:

```text
[INFO] Pipeline: csv_pipeline
[INFO] Records processed: 5
[INFO] Summary written to: .../data/processed/sales_summary.csv
```

Resumo gerado:

```csv
product,units,revenue
keyboard,2,300.00
mouse,4,200.00
notebook,3,7500.00
```

Workflow gerado:

```yaml
name: CI - csv_pipeline

on:
  push:
    branches: [main]
  pull_request:

jobs:
  quality:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.11", "3.12"]
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -e ".[dev]"
      - name: Ruff
        run: ruff check .
      - name: Mypy
        run: mypy src
      - name: Tests
        run: pytest -v
```

## Comportamento sem ferramentas no PATH

Com `PATH=/usr/bin:/bin`, a validação com quality gates reportou as
ferramentas ausentes e retornou exit code `1`:

```text
Non-conformities found:
  - Quality tool 'ruff' is not installed or not on PATH.
  - Quality tool 'mypy' is not installed or not on PATH.
```

O comportamento é o esperado, mas ainda precisa ser documentado no guia de
uso.

## Observações

- `desf document` preserva documentação existente por padrão.
- `desf ci` preserva workflow existente por padrão.
- O relatório de conformidade é sempre atualizado.
- Os quality gates executaram `ruff check .` e `mypy src` dentro do projeto.
- O exemplo continua conforme após a regeneração de docs e CI.

## Conclusão

**Aprovado no baseline.** O cenário A comprova o fluxo completo em um projeto
realista e versionado. A validação de instalação limpa a partir do wheel e os
cenários B e C permanecem para as próximas fases.
