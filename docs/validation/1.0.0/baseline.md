# Baseline e lacunas — Fase 1

- **Status:** Concluído
- **Fase:** 1 — Baseline e lacunas
- **Data:** 2026-12-08
- **Commit base:** `a9991df`
- **Versão do DESF:** 0.7.0
- **Ambiente:** WSL2 — Linux 6.18.33.2-microsoft-standard-WSL2 x86_64
- **Python:** 3.14.4

## 1. Decisões consideradas

As decisões D1–D6 do plano foram consideradas confirmadas para a execução
desta fase:

| ID | Decisão |
|---|---|
| D1 | Cenários A, B, C e D obrigatórios; E opcional |
| D2 | Suporte a Python 3.11–3.14 |
| D3 | Wheel + instalação limpa; PyPI fora do escopo |
| D4 | Feature freeze durante o 1.0.0 |
| D5 | Evidências em `docs/validation/1.0.0/` |
| D6 | SemVer a partir do 1.0.0 |

## 2. Escopo executado

- Fluxo completo no cenário A (`examples/csv_pipeline`).
- Geração e validação de um projeto novo a partir do template.
- Inventário da API pública, CLI e schema de configuração.
- Inventário de documentação, CI, empacotamento e artefatos de release.
- Construção de wheel e inspeção do conteúdo.
- Verificação do comportamento quando quality tools não estão no `PATH`.

As evidências detalhadas do cenário A estão em
[`csv-pipeline.md`](csv-pipeline.md).

## 3. Resultados do baseline

### 3.1 Cenário A — CSV batch

| Verificação | Resultado |
|---|---|
| `desf validate examples/csv_pipeline` | Exit `0`, conforme |
| `desf validate examples/csv_pipeline --quality` | Exit `0`, conforme |
| `desf document examples/csv_pipeline` | Exit `0`, docs preservados e relatório atualizado |
| `desf ci examples/csv_pipeline` | Exit `0`, workflow existente preservado |
| Pipeline do exemplo | Exit `0`, 5 registros processados |
| Testes do exemplo | 5 passando |
| Cópia limpa sem `docs/` e `.github/` | Docs e CI recriados; validação final conforme |

### 3.2 Projeto gerado pelo template

Projeto `baseline_project` gerado em diretório temporário:

| Verificação | Resultado |
|---|---|
| `desf generate baseline_project` | Exit `0` |
| `desf validate ... --quality` | Exit `0`, conforme |
| `desf document ...` | Exit `0`, docs existentes preservados e relatório criado |
| `desf ci ...` | Exit `0`, workflow criado |
| `pytest -q` no projeto | 1 teste passando |
| `python -m baseline_project.pipeline` | Exit `0` |
| `desf validate ... --quality` após execução | Exit `0`, conforme |

### 3.3 Ferramentas de qualidade ausentes

Com `PATH=/usr/bin:/bin`, a validação com quality gates retornou exit `1` e
reportou corretamente:

```text
Non-conformities found:
  - Quality tool 'ruff' is not installed or not on PATH.
  - Quality tool 'mypy' is not installed or not on PATH.
```

O comportamento é adequado, mas a documentação ainda não explica essa
dependência de `PATH`.

### 3.4 Empacotamento

Foi construído um wheel com `pip wheel . --no-deps`:

- arquivo: `data_engineering_standards-0.7.0-py3-none-any.whl`;
- 40 arquivos no total;
- 12 templates em `desf/resources/templates/`;
- 1 arquivo de padrões em `desf/resources/standards/default.yaml`;
- entry point `desf = desf.cli.main:app` presente.

A instalação limpa a partir do wheel ainda não foi executada; isso pertence à
Fase 3.

## 4. Inventário da API pública

| Módulo | Símbolos públicos relevantes |
|---|---|
| `desf` | `__version__` |
| `desf.core.config` | `load_config`, `ConfigFileNotFoundError`, `ConfigFileError`, `ConfigValidationError` |
| `desf.core.project` | `infer_project_name` |
| `desf.core.schemas` | `FrameworkConfig`, `ProjectConfig`, `QualityConfig`, `QualityToolConfig`, `ArchitectureConfig`, `SecurityConfig`, `DocumentationConfig`, `DocumentationFileConfig`, `CIConfig`, `StandardsConfig` |
| `desf.documentation` | `DocumentationGenerator`, `DocumentationGeneratorError`, `DocumentationResult` |
| `desf.documentation.generator` | Implementação do gerador de documentação |
| `desf.generators.ci` | `CIGenerator`, `CIGeneratorError`, `CIResult` |
| `desf.generators.project` | `ProjectGenerator`, `ProjectGeneratorError` |
| `desf.quality` | `QualityToolResult`, `run_quality_tool`, `run_quality_tools`, `DEFAULT_TIMEOUT_SECONDS` |
| `desf.resources` | `standards_file`, `templates_dir` |
| `desf.validators.documentation` | `validate_documentation` |
| `desf.validators.project` | `validate_project`, `validate_structure` |
| `desf.validators.quality` | `validate_quality` |
| `desf.validators.report` | `ValidationReport` |
| `desf.validators.security` | `validate_security` |

Observações:

- `desf.documentation` e `desf.quality` possuem `__all__`.
- `desf.generators` e `desf.validators` não reexportam símbolos; o uso depende
  dos submódulos.
- Não há documento de contrato da API pública nem política de compatibilidade
  além do que está no README.

## 5. Inventário da CLI

| Comando | Argumentos/opções | Comportamento | Exit code |
|---|---|---|---|
| `desf version` | — | Exibe a versão | `0` |
| `desf info` | — | Exibe informações do framework | `0` |
| `desf generate` | `project_name`, `--destination/-d` | Gera projeto | `0` ou `1` em erro |
| `desf validate` | `project_path`, `--config/-c`, `--quality/--no-quality` | Valida o projeto | `0` conforme, `1` não conforme/erro |
| `desf document` | `project_path`, `--config/-c`, `--quality/--no-quality`, `--force` | Gera docs, relatório e valida | `0` conforme, `1` não conforme/erro |
| `desf ci` | `project_path`, `--config/-c`, `--force` | Gera workflow de CI | `0` ou `1` em erro |

Observações:

- Os exit codes não estão documentados de forma explícita no README.
- `desf document` valida o projeto após gerar a documentação.
- `desf ci` não executa validação.
- Caminhos longos quebram linha na saída do Rich; é apenas cosmético.

## 6. Inventário da configuração

| Seção | Campos | Obrigatório? | Padrão |
|---|---|---|---|
| `framework` | `name`, `version` | Sim | — |
| `project` | `required_files`, `required_directories` | Sim | — |
| `quality` | `required_tools`, `tools`, `timeout_seconds` | `required_tools` sim | `tools=[]`, `timeout_seconds=120` |
| `architecture` | `require_modular_structure`, `require_separation_of_concerns` | Sim | — |
| `security` | `prohibit_hardcoded_credentials`, `require_environment_configuration` | Sim | — |
| `documentation` | `required_files`, `generated_files`, `compliance_report` | `required_files` sim | `generated_files=[]`, `compliance_report=docs/compliance-report.md` |
| `ci` | `provider`, `workflow_file`, `python_versions`, `run_quality` | Não | `github_actions`, `.github/workflows/ci.yml`, `["3.11", "3.12"]`, `true` |

Observações:

- O schema usa `extra="forbid"`; campos desconhecidos são rejeitados.
- Não há campo de versão do schema de configuração.
- Não há referência de configuração em `docs/`.
- O `default.yaml` e o `pyproject.toml` estão ambos em `0.7.0`.

## 7. Documentação, CI e release

| Item | Estado atual |
|---|---|
| README | Extenso e atualizado, com 14 seções |
| `docs/` | Apenas planejamento e evidências; sem guias de referência |
| Guia de CLI | Ausente |
| Referência de configuração | Ausente |
| Referência de API | Ausente |
| Guia de migração 0.x → 1.0.0 | Ausente |
| `CHANGELOG.md` | Ausente |
| Checklist de release | Ausente |
| `LICENSE` | Ausente; README informa “Licença a definir” |
| `CONTRIBUTING.md` | Ausente |
| `SECURITY.md` | Ausente |
| CI do repositório | Python 3.11 e 3.12 no GitHub Actions |
| Python local | 3.14.4; não há 3.11/3.12 instalados localmente |
| Cobertura de testes | Não medida |
| Workflow de release | Ausente |
| Build frontend | `build` não instalado; `python -m build` é sombreado pelo diretório local `build/` |

## 8. Métricas do baseline

| Métrica | Baseline |
|---|---|
| Testes do framework | 109 passando |
| `ruff check .` | Limpo |
| `mypy src/` | Limpo (21 arquivos) |
| Cenário A | Aprovado |
| Projeto gerado | Aprovado |
| Testes do exemplo | 5 passando |
| Testes do projeto gerado | 1 passando |
| Comandos da CLI | 6 |
| Versões Python no CI | 3.11, 3.12 |
| Versão Python local | 3.14.4 |
| Wheel construído | Sim |
| Templates no wheel | 12 |
| Padrões no wheel | 1 |
| Instalação limpa via wheel | Não executada |
| Cobertura | Não medida |

## 9. Backlog de lacunas

### 9.1 Bloqueantes

| ID | Lacuna | Evidência | Fase | Ação |
|---|---|---|---|---|
| B01 | Matriz Python não cobre 3.13/3.14 | CI usa 3.11 e 3.12; local usa 3.14 | 3 | Ampliar matriz e validar instalação/testes |
| B02 | Instalação limpa do wheel não validada | Wheel construído, mas não instalado em venv vazio | 3 | Criar teste de instalação e executar comandos principais |
| B03 | Contrato de API/CLI/configuração não documentado e congelado | Não há referência de API, CLI ou configuração | 4 | Escrever referências e declarar compatibilidade 1.0.0 |
| B04 | Documentação de uso insuficiente | `docs/` não tem guias; README concentra tudo | 4 | Criar guias de uso, CLI, configuração, API e migração |
| B05 | Artefatos de release ausentes | Sem `CHANGELOG.md`, checklist ou licença definida | 4 | Criar changelog, checklist e definir licença |
| B06 | Cenário C não implementado | Não há fixture não conforme validada pela CLI | 2 | Criar fixture e verificar mensagens e exit code |
| B07 | Cenário B não implementado | Existe apenas o exemplo CSV | 2 | Criar projeto customizado e validar o fluxo |
| B08 | Processo de build não definido | `build` ausente e `build/` local sombreia o módulo | 3/4 | Definir build em ambiente limpo e documentar |
| B09 | Cenário D não executado | Instalação limpa pendente | 3 | Executar instalação e registrar evidências |
| B10 | Matriz de sistemas suportados não documentada | Testes executados em WSL2/Linux | 3/4 | Definir suporte e, se viável, testar Windows no CI |

### 9.2 Desejáveis

| ID | Lacuna | Fase | Ação |
|---|---|---|---|
| D01 | Cobertura de testes não medida | 3 | Avaliar `pytest-cov` como métrica opcional |
| D02 | Documentos de comunidade ausentes | 4 | Avaliar `CONTRIBUTING.md` e `SECURITY.md` |
| D03 | Comportamento sem quality tools não documentado | 4 | Documentar dependência de `PATH` |
| D04 | Saída da CLI quebra caminhos longos | 4 | Ajustar largura/formatação do Rich, se necessário |
| D05 | Templates de docs do projeto e do gerador são duplicados | 4 | Avaliar consolidação sem ampliar escopo funcional |
| D06 | Sem job de Windows no CI | 3 | Avaliar `windows-latest` ou documentar limitação |
| D07 | Sem workflow de release | 4 | Automatizar build e anexar artefatos à release |
| D08 | Exportações públicas inconsistentes entre pacotes | 4 | Definir `__all__` e documentar a superfície pública |

### 9.3 Fora de escopo

| ID | Item |
|---|---|
| O01 | Novos validadores ou regras configuráveis |
| O02 | Novos provedores de CI e orquestradores |
| O03 | Relatórios HTML/JSON |
| O04 | Execução paralela dos quality gates |
| O05 | Publicação no PyPI |
| O06 | Versionamento do schema de configuração |
| O07 | Meta de cobertura obrigatória |

## 10. Conclusão

**Baseline aprovado.** O núcleo do framework funciona de ponta a ponta no
cenário A e em um projeto recém-gerado. Não foram encontrados bugs funcionais
bloqueantes nessa execução.

As lacunas são predominantemente de **validação adicional, compatibilidade,
documentação e processo de release**, não de funcionalidade central. O próximo
passo é a Fase 2, começando pelos cenários B (projeto customizado) e C
(projeto não conforme), sem adicionar novas funcionalidades ao framework.
