# DESF — Data Engineering Standards Framework

Framework para padronização e aceleração de projetos de Engenharia de Dados.

## 1. Sobre o projeto

O DESF (Data Engineering Standards Framework) é uma iniciativa voltada à aplicação de boas práticas de Engenharia de Software no desenvolvimento de soluções de Engenharia de Dados.

O objetivo é disponibilizar um framework reutilizável que facilite a criação, padronização, validação e manutenção de projetos de dados, promovendo qualidade, organização e consistência técnica.

A proposta é reduzir esforços repetitivos durante a inicialização de projetos e estabelecer uma base arquitetural comum para diferentes soluções de dados.

## 2. Objetivos

- Padronizar a estrutura de projetos de Engenharia de Dados.
- Promover boas práticas de arquitetura e desenvolvimento Python.
- Incentivar modularidade e separação de responsabilidades.
- Estabelecer padrões de qualidade e testes automatizados.
- Facilitar a manutenção e reutilização de componentes.
- Permitir evolução independente de provedores de cloud.
- Automatizar verificações de conformidade técnica.

## 3. Princípios arquiteturais

O desenvolvimento do framework segue os seguintes princípios:

- **Modularidade:** componentes independentes e organizados por responsabilidade.
- **Clean Architecture:** separação entre regras centrais e mecanismos externos.
- **Low Coupling:** redução do acoplamento entre módulos.
- **Testabilidade:** funcionalidades desenvolvidas considerando testes automatizados.
- **Cloud Agnostic:** independência de provedores específicos de infraestrutura.
- **Configuration Driven:** regras e configurações externas ao código.
- **Reusabilidade:** componentes preparados para utilização em diferentes projetos.

## 4. Arquitetura inicial

O framework utiliza uma arquitetura modular, com separação das responsabilidades por domínio funcional.

```text
data-engineering-standards/
├── src/
│   └── desf/
│       ├── cli/
│       │   ├── __init__.py
│       │   └── main.py
│       ├── core/
│       │   └── __init__.py
│       ├── generators/
│       │   └── __init__.py
│       ├── validators/
│       │   └── __init__.py
│       ├── quality/
│       │   └── __init__.py
│       └── documentation/
│           └── __init__.py
├── tests/
│   └── unit/
│       └── test_cli.py
├── standards/
├── templates/
├── docs/
├── .gitignore
├── pyproject.toml
└── README.md
```

### Responsabilidade dos módulos

| Módulo | Responsabilidade |
| --- | --- |
| `cli` | Interface de comandos do framework |
| `core` | Configurações, exceções e componentes centrais |
| `generators` | Geração de estruturas de projetos |
| `validators` | Validação de padrões arquiteturais |
| `quality` | Execução de verificações de qualidade |
| `documentation` | Geração de documentação |
| `standards` | Definição das regras de padronização |
| `templates` | Modelos reutilizáveis de projetos |
| `tests` | Testes automatizados |

## 5. Tecnologias utilizadas

| Tecnologia | Aplicação |
| --- | --- |
| Python 3.11+ | Linguagem principal |
| Typer | Interface CLI |
| Rich | Formatação de saída no terminal |
| PyYAML | Leitura de configurações YAML |
| Pydantic | Validação de configurações |
| Jinja2 | Geração de templates |
| Pytest | Testes automatizados |
| Ruff | Lint e formatação |
| MyPy | Verificação estática de tipos |
| Setuptools | Empacotamento Python |

## 6. Funcionalidades implementadas

### DESF v0.1.0 — Foundation

A primeira versão estabelece a fundação técnica do framework.

**Funcionalidades concluídas:**

- Estrutura inicial modular.
- Configuração do projeto utilizando `pyproject.toml`.
- Instalação em modo editável.
- Interface CLI utilizando Typer.
- Comando para exibição da versão.
- Comando para exibição de informações do framework.
- Configuração inicial de testes automatizados.
- Configuração de qualidade e tipagem estática.

### Comandos disponíveis

Exibir ajuda:

```bash
desf --help
```

Consultar versão:

```bash
desf version
```

Consultar informações:

```bash
desf info
```

## 7. Configuração do ambiente

### Pré-requisitos

- Python 3.11 ou superior.
- Git.
- VS Code ou IDE equivalente.

### Clonar o repositório

```bash
git clone <repository-url>
cd data-engineering-standards
```

### Criar ambiente virtual

**Windows:**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux / WSL:**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### Instalar dependências

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## 8. Qualidade de código

O projeto adota verificações automatizadas desde a primeira versão.

### MyPy

Verificação estática de tipos:

```bash
mypy src/
```

A configuração utiliza o modo strict, exigindo tipagem explícita nas funções e maior rigor na implementação.

### Ruff

Análise estática:

```bash
ruff check .
```

### Pytest

Execução dos testes:

```bash
pytest -v
```

### Critérios de qualidade

- Funções com tipagem explícita.
- Código organizado por responsabilidade.
- Testes automatizados.
- Tratamento adequado de erros.
- Padrões consistentes de desenvolvimento.

## 9. Roadmap

| Versão | Entrega | Status |
| --- | --- | --- |
| 0.1.0 | Fundação e CLI inicial | Concluído |
| 0.2.0 | Configuration Manager | Planejado |
| 0.3.0 | Project Generator | Planejado |
| 0.4.0 | Standards Validator | Planejado |
| 0.5.0 | Quality Engine | Planejado |
| 0.6.0 | Documentação automatizada | Planejado |
| 0.7.0 | CI/CD e integração | Planejado |
| 1.0.0 | MVP validado e demonstrável | Planejado |

## 10. Próximas evoluções

As próximas entregas contemplam:

- Implementação do Configuration Manager para carregamento e validação de configurações YAML.
- Desenvolvimento do Project Generator utilizando templates Jinja2.
- Implementação de regras configuráveis de padronização.
- Desenvolvimento do Standards Validator.
- Integração das ferramentas de qualidade.
- Criação de templates reutilizáveis para pipelines de dados.
- Documentação e demonstração de aplicabilidade.

## 11. Impacto esperado

O DESF busca contribuir para a evolução da Engenharia de Dados por meio da aplicação de práticas consolidadas de Engenharia de Software.

**Resultados esperados:**

- Redução do esforço de inicialização de projetos.
- Maior padronização técnica.
- Melhoria da qualidade e manutenibilidade do código.
- Reutilização de estruturas e componentes.
- Facilidade de integração com diferentes tecnologias e ambientes.
- Disseminação de boas práticas de engenharia na área de dados.

## 12. Status do projeto

- **Versão atual:** 0.1.0 — Foundation.
- **Fase atual:** Estruturação da fundação técnica e interface de execução.
- **Próxima entrega:** Configuration Manager.

---

**DESF — Data Engineering Standards Framework**  
Engenharia de Software aplicada à Engenharia de Dados.
