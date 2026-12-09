# DESF — Data Engineering Standards Framework

Framework Python para padronização, geração e validação de projetos de Engenharia de Dados.

**Versão atual:** 0.7.0  
**Status:** Em desenvolvimento — CI/CD e integrações implementados (workflow GitHub Actions configurável).

---

## 1. Sobre o projeto

O **DESF (Data Engineering Standards Framework)** é um framework desenvolvido para estabelecer padrões de engenharia de software aplicados a projetos de Engenharia de Dados.

Seu objetivo é reduzir retrabalho, melhorar a qualidade do código, promover reutilização e facilitar a manutenção de pipelines e soluções de dados.

A proposta é oferecer uma estrutura reutilizável, modular e independente de provedores de cloud, permitindo que equipes adotem boas práticas desde a criação de seus projetos.

## 2. Objetivos

- Padronizar a estrutura de projetos de Engenharia de Dados.
- Automatizar a criação de projetos e pipelines.
- Centralizar configurações e padrões técnicos.
- Estabelecer critérios de qualidade e organização.
- Facilitar testes, manutenção e evolução dos projetos.
- Promover independência de infraestrutura e provedores cloud.

## 3. Princípios arquiteturais

O desenvolvimento do DESF segue os seguintes princípios:

- **Simplicidade:** evitar complexidade desnecessária.
- **Modularidade:** separar responsabilidades.
- **Baixo acoplamento:** permitir evolução independente dos componentes.
- **Testabilidade:** validar funcionalidades desde o início.
- **Configuração externa:** evitar configurações espalhadas pelo código.
- **Observabilidade:** estabelecer padrões para logs e execução.
- **Cloud agnostic:** manter o núcleo independente de provedores de infraestrutura.
- **Reutilização:** disponibilizar componentes aplicáveis a diferentes projetos.

## 4. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.11+ | Linguagem principal |
| Typer | Interface CLI |
| Rich | Saída formatada no terminal |
| PyYAML | Leitura de configurações YAML |
| Pydantic | Validação de configurações |
| Jinja2 | Renderização de templates |
| Pytest | Testes automatizados |
| Ruff | Lint e formatação |
| MyPy | Verificação estática de tipos |
| Setuptools | Empacotamento |

## 5. Arquitetura

O DESF utiliza uma arquitetura modular, organizada em componentes com responsabilidades específicas.

```text
DESF
│
├── CLI
│   └── Interface de comandos
│
├── Core
│   ├── Configurações
│   ├── Schemas
│   └── Exceções
│
├── Generators
│   ├── Geração de projetos
│   └── Integração CI/CD
│
├── Validators
│   └── Validação de padrões
│
├── Quality
│   └── Verificações de qualidade
│
├── Documentation
│   └── Documentação automatizada
│
├── Standards
│   └── Regras e padrões YAML
│
├── Templates
│   └── Modelos de projetos
│
└── Tests
    └── Testes automatizados
```

O núcleo do framework não deve depender diretamente de serviços AWS, Azure ou outros provedores. Integrações específicas poderão ser adicionadas futuramente por meio de adaptadores.

## 6. Estrutura do repositório

```text
data-engineering-standards/
│
├── src/
│   └── desf/
│       ├── cli/
│       ├── core/
│       ├── generators/
│       │   ├── ci.py
│       │   └── project.py
│       ├── validators/
│       │   ├── project.py
│       │   └── security.py
│       ├── resources/
│       │   ├── standards/
│       │   │   └── default.yaml
│       │   └── templates/
│       │       ├── ci/
│       │       ├── documentation/
│       │       └── python_pipeline/
│       ├── quality/
│       │   └── engine.py
│       └── documentation/
│           └── generator.py
│
├── tests/
│   └── unit/
│
├── examples/
│   └── csv_pipeline/
│
├── docs/
│
├── pyproject.toml
└── README.md
```

Projetos gerados **não fazem parte do repositório**. O diretório `generated/`
é apenas uma saída local, ignorada pelo git; para consumir um projeto em outro
escopo, gere-o fora da árvore do DESF (veja a seção de geração abaixo).

## 7. Funcionalidades implementadas

### 0.1.0 — Foundation

- Estrutura inicial do framework.
- Organização modular.
- Configuração do projeto Python.
- Interface CLI inicial.
- Comandos de informação e versão.
- Configuração de testes automatizados.

### 0.2.0 — Configuration Manager

- Leitura de arquivos YAML.
- Validação de configurações utilizando Pydantic.
- Schemas tipados.
- Tratamento de erros de leitura e validação.
- Configuração inicial de padrões em `src/desf/resources/standards/default.yaml`.

### 0.3.0 — Project Generator

- Geração automatizada de projetos Python.
- Utilização de templates Jinja2.
- Substituição dinâmica do nome do projeto.
- Criação de diretórios e arquivos.
- Validação de nomes de projetos.
- Proteção contra sobrescrita de projetos existentes.
- Tratamento de falhas durante a geração.
- Template inicial para pipelines Python.
- Declaração de dependências dos projetos gerados.

### 0.4.0 — Standards Validator

Implementação do mecanismo de validação de conformidade de projetos.

Funcionalidades:

- Verificação da existência do diretório do projeto.
- Validação de arquivos e diretórios obrigatórios.
- Validação de padrões arquiteturais:
  - estrutura modular com pacotes Python em `src/`;
  - separação de responsabilidades (testes e configurações fora de `src/`).
- Validação de segurança baseada em AST:
  - detecção de credenciais embutidas no código;
  - exigência de configuração via variáveis de ambiente.
- Validação de qualidade:
  - verificação de ferramentas obrigatórias declaradas em `pyproject.toml`.
- Validação de documentação:
  - verificação de arquivos de documentação obrigatórios.
- Validadores orientados pelas seções do `default.yaml`.
- Validação agregada via `validate_project`.
- Exposição de geração e validação via CLI (`desf generate` e `desf validate`).
- Geração de relatório de validação e identificação de não conformidades.
- Testes automatizados dos cenários de validação.

O componente utiliza as regras definidas em `src/desf/resources/standards/default.yaml` para comparar o projeto com os requisitos configurados de estrutura, arquitetura, segurança, qualidade e documentação.

### 0.5.0 — Quality Engine

Execução de ferramentas de análise estática configuradas nos padrões.

Funcionalidades:

- Execução das ferramentas por projeto, a partir de `quality.tools` no YAML.
- Comandos configuráveis como listas de argumentos (sem shell).
- Captura padronizada de saída e código de retorno.
- Tratamento de ferramenta ausente do `PATH` e timeout configurável.
- Agregação dos resultados no relatório de validação.
- Integração opt-in ao fluxo de validação (`run_quality=True`) e à CLI
  (`--quality`).
- Configuração padrão executando `ruff check .` e `mypy src`.

A execução é opt-in: `validate_project` e `desf validate` continuam apenas
verificando a declaração das ferramentas por padrão. Use `run_quality=True` ou
`desf validate --quality` para executar os quality gates.

### 0.6.0 — Documentation

Geração automatizada de documentação técnica padronizada.

Funcionalidades:

- Geração de documentos a partir de `documentation.generated_files` no YAML.
- Templates Jinja2 empacotados em `src/desf/resources/templates/documentation/`.
- Criação de arquivos ausentes sem sobrescrever documentação existente.
- Opção de sobrescrita explícita com `--force`.
- Relatório de conformidade em Markdown a partir da validação agregada.
- Registro do status, das não conformidades e da execução dos quality gates.
- Comando `desf document` com validação automática do projeto após a geração.

O relatório de conformidade é gravado em `documentation.compliance_report`
(padrão: `docs/compliance-report.md`) e sempre reflete a última validação.

### 0.7.0 — CI/CD e integrações

Geração de workflows de integração contínua para os projetos padronizados.

Funcionalidades:

- Configuração da integração na seção `ci` do YAML.
- Geração de workflow GitHub Actions a partir de template Jinja2.
- Matriz de versões Python configurável (`ci.python_versions`).
- Instalação das dependências de desenvolvimento do projeto.
- Execução de `ruff`, `mypy` e `pytest` no pipeline.
- Quality gates opcionais via `ci.run_quality`.
- Preservação de workflows existentes, com sobrescrita explícita via `--force`.
- Comando `desf ci` para integrar projetos existentes.
- Workflow de CI do próprio DESF em `.github/workflows/ci.yml`.

Projetos gerados declaram `mypy` nas dependências de desenvolvimento, mantendo
o workflow compatível com as verificações locais.

## 8. Instalação para desenvolvimento

Clone o repositório:

```bash
git clone <URL_DO_REPOSITORIO>
cd data-engineering-standards
```

Crie o ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale o framework:

```bash
python -m pip install -e ".[dev]"
```

## 9. Utilização

Os comandos `desf` ficam disponíveis após ativar o ambiente virtual onde o
framework foi instalado:

```bash
cd data-engineering-standards
source .venv/bin/activate
desf version
```

Se preferir não ativar o ambiente, use o executável diretamente:

```bash
.venv/bin/desf version
```

### Consultar versão

```bash
desf version
```

### Consultar informações

```bash
desf info
```

### Exemplo de uso

O repositório inclui um exemplo versionado em `examples/csv_pipeline`: um
pipeline que lê um CSV de vendas, agrega os valores por produto e grava um
resumo.

```bash
cd examples/csv_pipeline
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m csv_pipeline.pipeline
pytest -v
```

Com o ambiente do DESF ativado, o exemplo também pode ser validado,
documentado e integrado ao CI a partir da raiz do repositório:

```bash
source .venv/bin/activate
desf validate examples/csv_pipeline --quality
desf document examples/csv_pipeline
desf ci examples/csv_pipeline
```

O `.venv` do exemplo serve para executar o pipeline e seus testes. Os comandos
`desf` usam o ambiente da raiz, onde o framework está instalado.

O exemplo é verificado pelos testes do framework, que garantem que ele
permanece conforme aos padrões e que o pipeline executa de ponta a ponta.

### Carregar padrões

```python
from desf.core.config import load_config
from desf.resources import standards_file

config = load_config(standards_file())

print(config.framework.name)
print(config.framework.version)
```

Os padrões e templates padrão são empacotados junto com o framework e
podem ser localizados por `desf.resources`. Também é possível informar um
caminho próprio para `load_config`.

### Gerar um projeto

```python
from desf.generators.project import ProjectGenerator
from desf.resources import templates_dir

generator = ProjectGenerator(templates_dir())

project_path = generator.generate(
    project_name="meu_pipeline",
    destination="generated",
)

print(f"Projeto criado em: {project_path}")
```

O `destination` é o diretório onde o projeto será criado. Use um caminho fora
do repositório do DESF quando o pipeline for consumido em outro escopo. O
diretório `generated/` é apenas uma convenção local e está no `.gitignore`.

### Validar um projeto

```python
from desf.core.config import load_config
from desf.resources import standards_file
from desf.validators.project import validate_project

config = load_config(standards_file())

report = validate_project(
    project_path="generated/meu_pipeline",
    config=config,
)

if report.is_valid:
    print("Projeto em conformidade com os padrões DESF.")
else:
    print("Não conformidades encontradas:")

    for error in report.errors:
        print(f"- {error}")
```

A validação de projeto agrega as verificações estruturais, arquiteturais,
de segurança, de qualidade e de documentação, conforme configurado em
`src/desf/resources/standards/default.yaml`. Também é possível executar cada
validador isoladamente (`validate_structure`, `validate_security`,
`validate_quality`, `validate_documentation`).

Por padrão, a validação de qualidade apenas confere se as ferramentas
obrigatórias estão declaradas em `pyproject.toml`. Use `run_quality=True` para
executar os quality gates configurados em `quality.tools`:

```python
report = validate_project(
    project_path="generated/meu_pipeline",
    config=config,
    run_quality=True,
)
```

### Gerar documentação

```python
from desf.core.config import load_config
from desf.documentation import DocumentationGenerator
from desf.resources import standards_file, templates_dir

config = load_config(standards_file())

result = DocumentationGenerator(templates_dir()).generate(
    project_path="generated/meu_pipeline",
    config=config,
)

print(f"Relatório: {result.compliance_report}")
```

O gerador cria apenas os arquivos ausentes, preservando documentação já
personalizada. Use `force=True` para sobrescrever os documentos
configurados. A validação do projeto é executada após a geração e fica
disponível em `result.validation`; use `run_quality=True` para incluir os
quality gates no relatório de conformidade.

### Gerar integração de CI

```python
from desf.core.config import load_config
from desf.generators.ci import CIGenerator
from desf.resources import standards_file, templates_dir

config = load_config(standards_file())

result = CIGenerator(templates_dir()).generate(
    project_path="generated/meu_pipeline",
    config=config,
)

print(f"Workflow: {result.workflow_path} ({result.status})")
```

O workflow é gravado em `ci.workflow_file` (padrão:
`.github/workflows/ci.yml`). A matriz de versões vem de `ci.python_versions`.
Use `force=True` para sobrescrever um workflow existente e
`ci.run_quality=False` para gerar um pipeline apenas com testes.

### Gerar, validar e integrar pela CLI

Gerar um projeto:

```bash
desf generate meu_pipeline --destination generated
```

Validar um projeto:

```bash
desf validate generated/meu_pipeline
```

O comando `validate` retorna código de saída diferente de zero quando há
não conformidades, permitindo uso em pipelines de CI. Use `--config` para
informar um arquivo de padrões próprio.

Por padrão, as ferramentas de qualidade não são executadas. Use `--quality`
para executar os quality gates configurados:

```bash
desf validate generated/meu_pipeline --quality
```

Ferramentas ausentes do `PATH` e timeouts são reportados como não
conformidades, junto com as demais verificações.

Gerar documentação padronizada e relatório de conformidade:

```bash
desf document generated/meu_pipeline
```

O comando `document` preserva documentos existentes; use `--force` para
sobrescrevê-los e `--quality` para executar os quality gates antes de gerar o
relatório. O código de saída é diferente de zero quando o projeto permanece
não conforme.

Gerar workflow de CI:

```bash
desf ci generated/meu_pipeline
```

O comando `ci` preserva um workflow existente; use `--force` para
sobrescrevê-lo. Use `--config` para informar padrões próprios, incluindo
provedor, arquivo de destino, versões Python e quality gates.

Projetos gerados são artefatos de saída e não devem ser comitados junto ao
desf. O diretório `generated/` é ignorado pelo git; para manter o projeto
separado do gerador, informe um destino externo, por exemplo
`--destination ~/projetos`.

### Executar um projeto gerado

Entre na pasta do projeto:

```bash
cd generated/meu_pipeline
```

Instale as dependências:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Execute o pipeline:

```bash
python -m meu_pipeline.pipeline
```

Execute os testes:

```bash
pytest -v
```

## 10. Qualidade e testes

O desenvolvimento do framework utiliza ferramentas automatizadas para verificar qualidade e consistência.

Executar testes:

```bash
pytest -v
```

Verificar qualidade do código:

```bash
ruff check .
```

Verificar tipagem:

```bash
mypy src/
```

As funcionalidades implementadas devem possuir testes automatizados e passar pelas verificações de qualidade antes de serem consideradas concluídas.

O repositório executa essas verificações automaticamente no workflow
`.github/workflows/ci.yml` em pushes para `main` e pull requests.

## 11. Roadmap

| Versão | Entrega | Status |
|---|---|---|
| 0.1.0 | Foundation | Concluído |
| 0.2.0 | Configuration Manager | Concluído |
| 0.3.0 | Project Generator | Concluído |
| 0.4.0 | Standards Validator | Concluído |
| 0.5.0 | Quality Engine | Concluído |
| 0.6.0 | Documentação automatizada | Concluído |
| 0.7.0 | CI/CD e integrações | Concluído |
| 1.0.0 | MVP validado | Planejado |

O planejamento detalhado da validação do MVP está em
[`docs/planning/1.0.0-mvp-validation.md`](docs/planning/1.0.0-mvp-validation.md).

## 12. Próximas evoluções

### 0.4.x — Evolução do Standards Validator

Arquitetura, segurança, qualidade e documentação já são validadas a partir
dos padrões configurados. Permanecem como evoluções:

- Ampliação das regras configuráveis.
- Relatório de conformidade mais detalhado (categorias e severidade).

### 0.5.x — Evolução do Quality Engine

- Suportar verificações adicionais por ferramenta (formato, tolerância de saída).
- Relatório padronizado com severidade por não conformidade.
- Execução paralela dos quality gates.

### 0.6.x — Evolução da documentação

- Ampliar os templates de documentação por tipo de projeto.
- Incluir sumário de módulos e docstrings na documentação gerada.
- Gerar relatórios de conformidade em outros formatos (HTML, JSON).

### 0.7.x — Evolução das integrações

- Suportar outros provedores de CI além do GitHub Actions.
- Integrar com ferramentas de orquestração de pipelines.
- Evoluir adaptadores para diferentes ambientes.

### 1.0.0 — MVP validado

- Consolidar funcionalidades.
- Validar o framework em projetos reais.
- Documentar resultados e evidências de utilização.

## 13. Visão futura

O DESF pretende evoluir para uma plataforma de padronização de projetos de Engenharia de Dados, oferecendo mecanismos automatizados de geração, validação, qualidade e documentação.

A arquitetura permitirá incorporar novos templates, integrações e adaptadores sem comprometer a independência do núcleo.

## 14. Licença

Licença a definir.
