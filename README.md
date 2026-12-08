# DESF — Data Engineering Standards Framework

Framework Python para padronização, geração e validação de projetos de Engenharia de Dados.

**Versão atual:** 0.4.0  
**Status:** Em desenvolvimento — Standards Validator implementado.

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
│   └── Geração de projetos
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
│       ├── validators/
│       │   └── project.py
│       ├── quality/
│       └── documentation/
│
├── standards/
│   └── default.yaml
│
├── templates/
│   └── python_pipeline/
│
├── tests/
│   └── unit/
│
├── docs/
│
├── generated/
│
├── pyproject.toml
└── README.md
```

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
- Configuração inicial de padrões em `standards/default.yaml`.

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

Implementação do mecanismo inicial de validação de conformidade de projetos.

Funcionalidades:

- Verificação da existência do diretório do projeto.
- Validação de arquivos obrigatórios.
- Validação de diretórios obrigatórios.
- Reutilização das configurações carregadas pelo Configuration Manager.
- Geração de relatório de validação.
- Identificação de não conformidades.
- Testes automatizados dos cenários de validação.

O componente utiliza as regras definidas em `standards/default.yaml` para comparar a estrutura do projeto com os requisitos configurados.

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

### Consultar versão

```bash
desf version
```

### Consultar informações

```bash
desf info
```

### Carregar padrões

```python
from desf.core.config import load_config

config = load_config("standards/default.yaml")

print(config.framework.name)
print(config.framework.version)
```

### Gerar um projeto

```python
from desf.generators.project import ProjectGenerator

generator = ProjectGenerator("templates")

project_path = generator.generate(
    project_name="meu_pipeline",
    destination="generated",
)

print(f"Projeto criado em: {project_path}")
```

### Validar um projeto

```python
from desf.core.config import load_config
from desf.validators.project import validate_project

config = load_config("standards/default.yaml")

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

## 11. Roadmap

| Versão | Entrega | Status |
|---|---|---|
| 0.1.0 | Foundation | Concluído |
| 0.2.0 | Configuration Manager | Concluído |
| 0.3.0 | Project Generator | Concluído |
| 0.4.0 | Standards Validator | Implementação inicial concluída |
| 0.5.0 | Quality Engine | Planejado |
| 0.6.0 | Documentação automatizada | Planejado |
| 0.7.0 | CI/CD e integrações | Planejado |
| 1.0.0 | MVP validado | Planejado |

## 12. Próximas evoluções

### 0.4.x — Evolução do Standards Validator

- Validação de padrões arquiteturais.
- Verificação de requisitos de segurança.
- Ampliação das regras configuráveis.
- Integração do Validator com a CLI.
- Relatório de conformidade mais detalhado.

### 0.5.0 — Quality Engine

- Integrar verificações de qualidade.
- Executar ferramentas de análise estática.
- Padronizar resultados das verificações.

### 0.6.0 — Documentation

- Gerar documentação automaticamente.
- Padronizar documentação técnica.
- Criar relatórios de conformidade.

### 0.7.0 — CI/CD e integrações

- Automatizar validações em pipelines CI/CD.
- Preparar integração com ferramentas de orquestração.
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