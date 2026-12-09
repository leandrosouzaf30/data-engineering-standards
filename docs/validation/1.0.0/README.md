# Evidências de validação — DESF 1.0.0

- **Status:** Fase 1 concluída; Fases 2–4 pendentes
- **Versão avaliada:** 0.7.0
- **Data da última atualização:** 2026-12-08
- **Plano:** [`docs/planning/1.0.0-mvp-validation.md`](../../planning/1.0.0-mvp-validation.md)

Este diretório reúne as evidências reproduzíveis da validação do MVP. Cada
cenário deve registrar comandos, resultados, ambiente e problemas encontrados.

## Cenários

| Cenário | Status | Evidência |
|---|---|---|
| A. CSV batch | Concluído no baseline | [`csv-pipeline.md`](csv-pipeline.md) |
| B. Projeto gerado e customizado | Pendente | `custom-project.md` (a criar na Fase 2) |
| C. Projeto não conforme | Pendente | `non-conformant-project.md` (a criar na Fase 2) |
| D. Instalação limpa | Pendente | `clean-install.md` (a criar na Fase 3) |
| E. Projeto real | Opcional | A definir |

O baseline completo, incluindo inventário de API/CLI/configuração e backlog de
lacunas, está em [`baseline.md`](baseline.md).

## Template de evidência

Use a estrutura abaixo ao registrar um novo cenário.

```markdown
# Cenário — <nome>

## Metadados

- Data:
- Commit:
- Versão do DESF:
- Sistema operacional:
- Versão do Python:

## Objetivo

<O que este cenário prova.>

## Comandos executados

| Comando | Exit code | Resultado resumido |
|---|---|---|
| `<comando>` | `0` | <resultado> |

## Evidências

- Relatório de conformidade:
- Workflow gerado:
- Saída dos testes:
- Arquivo de saída do pipeline:

## Problemas encontrados

- <Problema, impacto e correção aplicada.>

## Conclusão

<Aprovado, aprovado com ressalvas ou reprovado.>
```

## Convenções

- Registrar o commit e a versão exatos usados na execução.
- Preferir resumos e trechos relevantes a logs completos.
- Não versionar artefatos gerados e descartáveis, como `data/processed/` e
  `docs/compliance-report.md` dos exemplos.
- Toda correção encontrada durante a validação deve ser registrada no backlog
  e vinculada ao commit que a resolveu.
