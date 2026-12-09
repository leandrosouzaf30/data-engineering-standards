# csv_pipeline

Exemplo de uso do DESF: pipeline simples que consome dados de um arquivo CSV,
agrega as vendas por produto e grava um resumo em outro CSV.

O projeto foi criado a partir do template `python_pipeline` e adaptado para um
cenário próximo do real. Ele permanece compatível com os padrões do DESF e é
validado pelos testes do framework.

## Fluxo

```text
data/sales.csv
      |
      v
read_sales()  ->  summarize_sales()  ->  write_summary()
                                              |
                                              v
                              data/processed/sales_summary.csv
```

## Dados de entrada

O arquivo `data/sales.csv` possui as colunas:

| Coluna | Descrição |
|---|---|
| `order_id` | Identificador do pedido |
| `order_date` | Data do pedido (ISO 8601) |
| `product` | Nome do produto |
| `quantity` | Quantidade vendida |
| `unit_price` | Preço unitário |

## Execução

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"

python -m csv_pipeline.pipeline
```

O resumo é gravado em `data/processed/sales_summary.csv` com as colunas
`product`, `units` e `revenue`.

## Testes

```bash
pytest -v
```

## Validação com o DESF

Com o DESF instalado, valide o projeto, gere a documentação e o workflow de CI:

```bash
desf validate . --quality
desf document .
desf ci .
```

O comando `document` cria `docs/compliance-report.md` a partir da última
validação. O comando `ci` mantém o workflow existente em
`.github/workflows/ci.yml`; use `--force` para regenerá-lo.

## Estrutura

- `configs/`: configuração do pipeline.
- `data/`: dados de entrada e saída processada (a saída é ignorada pelo git).
- `docs/`: arquitetura e guia de uso.
- `src/csv_pipeline/`: código do pipeline.
- `tests/`: testes automatizados.
