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

Os comandos `desf` usam o ambiente virtual da raiz do repositório, onde o
framework está instalado. A partir desta pasta:

```bash
cd ../..
source .venv/bin/activate

desf validate examples/csv_pipeline --quality
desf document examples/csv_pipeline
desf ci examples/csv_pipeline
```

Se estiver com o `.venv` do exemplo ativado, execute `deactivate` antes de
ativar o ambiente da raiz. Sem ativar o ambiente, use `.venv/bin/desf` a partir
da raiz do repositório.

O comando `document` cria `docs/compliance-report.md` a partir da última
validação. O comando `ci` mantém o workflow existente em
`.github/workflows/ci.yml`; use `--force` para regenerá-lo.

## Solução de problemas

Se `python3 -m venv .venv` falhar apontando para um caminho antigo, como
`examples/.venv/bin/python3`, o shell ainda tem um ambiente virtual ativado ou
um caminho em cache. Saia do ambiente, limpe o cache e use o Python do sistema:

```bash
deactivate 2>/dev/null || true
hash -r
rm -rf .venv
/usr/bin/python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Estrutura

- `configs/`: configuração do pipeline.
- `data/`: dados de entrada e saída processada (a saída é ignorada pelo git).
- `docs/`: arquitetura e guia de uso.
- `src/csv_pipeline/`: código do pipeline.
- `tests/`: testes automatizados.
