# Getting Started — csv_pipeline

## Requisitos

- Python 3.11+

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Execução

```bash
python -m csv_pipeline.pipeline
```

O comando lê `data/sales.csv` e grava o resumo em
`data/processed/sales_summary.csv`.

## Testes

```bash
pytest -v
```

## Validação

Com o DESF instalado:

```bash
desf validate . --quality
desf document .
```
