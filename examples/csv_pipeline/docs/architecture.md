# Arquitetura — csv_pipeline

O pipeline lê um arquivo CSV de vendas, agrega os valores por produto e grava
um resumo pronto para consumo analítico.

## Componentes

- **Configuração:** `configs/config.yaml` define os caminhos de entrada e saída.
- **Ingestão:** `read_sales` lê o CSV e converte cada linha em um `Sale`.
- **Transformação:** `summarize_sales` agrupa por produto e calcula unidades e receita.
- **Carga:** `write_summary` grava o resumo em CSV no diretório de saída.

## Fluxo de dados

1. `load_config` resolve os caminhos relativos à raiz do projeto.
2. `read_sales` valida e tipa os registros do arquivo de entrada.
3. `summarize_sales` acumula quantidade e receita por produto.
4. `write_summary` cria o diretório de saída e grava o arquivo final.

## Decisões

- Apenas a biblioteca padrão é usada para ler e gravar CSV.
- O YAML é usado para manter a configuração fora do código.
- Erros de configuração são reportados por exceções explícitas.
