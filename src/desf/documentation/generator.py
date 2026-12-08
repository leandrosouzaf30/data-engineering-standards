"""Generate standardized technical documentation for DESF projects."""

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jinja2 import (
    Environment,
    FileSystemLoader,
    StrictUndefined,
    TemplateError,
)

from desf.core.schemas import StandardsConfig
from desf.validators.project import validate_project
from desf.validators.report import ValidationReport

_DOCUMENTATION_DIRECTORY = "documentation"
_COMPLIANCE_REPORT_TEMPLATE = "compliance-report.md.j2"


class DocumentationGeneratorError(Exception):
    """Raised when documentation generation fails."""


@dataclass(frozen=True)
class DocumentationResult:
    """Outcome of a documentation generation run."""

    project_path: Path
    created: tuple[Path, ...]
    updated: tuple[Path, ...]
    skipped: tuple[Path, ...]
    compliance_report: Path
    validation: ValidationReport


class DocumentationGenerator:
    """Generate standardized documentation and compliance reports."""

    def __init__(self, templates_dir: str | Path) -> None:
        self.templates_dir = Path(templates_dir)
        documentation_templates = (
            self.templates_dir / _DOCUMENTATION_DIRECTORY
        )

        if not documentation_templates.is_dir():
            raise DocumentationGeneratorError(
                "Documentation templates not found: "
                f"{documentation_templates}"
            )

        self.environment = Environment(
            loader=FileSystemLoader(str(documentation_templates)),
            undefined=StrictUndefined,
            keep_trailing_newline=True,
            autoescape=False,
        )

    @staticmethod
    def project_name(project_path: str | Path) -> str:
        """Return the project name from pyproject.toml or the directory."""
        root = Path(project_path)
        pyproject_path = root / "pyproject.toml"

        if pyproject_path.is_file():
            try:
                with pyproject_path.open("rb") as file:
                    data: dict[str, Any] = tomllib.load(file)
            except (OSError, tomllib.TOMLDecodeError):
                data = {}

            project = data.get("project")

            if isinstance(project, dict):
                name = project.get("name")

                if isinstance(name, str) and name.strip():
                    return name.strip()

        return root.name

    def generate(
        self,
        project_path: str | Path,
        config: StandardsConfig,
        run_quality: bool = False,
        force: bool = False,
    ) -> DocumentationResult:
        """Generate documentation files and a compliance report."""
        root = Path(project_path).resolve()

        if not root.is_dir():
            raise DocumentationGeneratorError(
                f"Project directory not found: {root}"
            )

        project_name = self.project_name(root)
        context = self._template_context(project_name, config)

        created: list[Path] = []
        updated: list[Path] = []
        skipped: list[Path] = []
        rendered: list[tuple[Path, str, bool]] = []

        for file_config in config.documentation.generated_files:
            target = self._resolve_path(root, file_config.path)

            if target.exists() and not force:
                skipped.append(target)
                continue

            rendered.append(
                (
                    target,
                    self._render(file_config.template, context),
                    target.exists(),
                )
            )

        for target, content, existed in rendered:
            self._write(target, content)

            if existed:
                updated.append(target)
            else:
                created.append(target)

        validation = validate_project(
            root,
            config,
            run_quality=run_quality,
        )
        report_path = self._resolve_path(
            root,
            config.documentation.compliance_report,
        )
        report_content = self._render(
            _COMPLIANCE_REPORT_TEMPLATE,
            {
                **context,
                "status": (
                    "Conforme" if validation.is_valid else "Não conforme"
                ),
                "error_count": len(validation.errors),
                "quality_gates_label": "Sim" if run_quality else "Não",
                "summary": self._compliance_summary(validation),
            },
        )

        self._write(report_path, report_content)

        return DocumentationResult(
            project_path=root,
            created=tuple(created),
            updated=tuple(updated),
            skipped=tuple(skipped),
            compliance_report=report_path,
            validation=validation,
        )

    @staticmethod
    def _compliance_summary(report: ValidationReport) -> str:
        if report.is_valid:
            return (
                "O projeto atende aos requisitos configurados de estrutura, "
                "arquitetura, segurança, qualidade e documentação."
            )

        errors = "\n".join(f"- {error}" for error in report.errors)

        return f"## Não conformidades\n\n{errors}"

    @staticmethod
    def _template_context(
        project_name: str,
        config: StandardsConfig,
    ) -> dict[str, str]:
        required_tools = ", ".join(config.quality.required_tools) or "nenhuma"
        quality_gates = (
            ", ".join(tool.name for tool in config.quality.tools) or "nenhum"
        )

        return {
            "project_name": project_name,
            "framework_name": config.framework.name,
            "framework_version": config.framework.version,
            "required_tools": required_tools,
            "quality_gates": quality_gates,
        }

    def _render(self, template_name: str, context: dict[str, Any]) -> str:
        try:
            template = self.environment.get_template(template_name)
            return template.render(**context)
        except TemplateError as exc:
            raise DocumentationGeneratorError(
                f"Unable to render documentation template '{template_name}': "
                f"{exc}"
            ) from exc

    @staticmethod
    def _write(target: Path, content: str) -> None:
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        except OSError as exc:
            raise DocumentationGeneratorError(
                f"Unable to write documentation file {target}: {exc}"
            ) from exc

    @staticmethod
    def _resolve_path(root: Path, relative_path: str) -> Path:
        target = (root / relative_path).resolve()

        if not target.is_relative_to(root):
            raise DocumentationGeneratorError(
                f"Documentation path escapes project directory: {relative_path}"
            )

        return target
