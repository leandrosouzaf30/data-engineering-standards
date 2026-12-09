"""Generate CI/CD integration files for DESF projects."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from jinja2 import (
    Environment,
    FileSystemLoader,
    StrictUndefined,
    TemplateError,
)

from desf.core.project import infer_project_name
from desf.core.schemas import StandardsConfig

_CI_DIRECTORY = "ci"
_CI_TEMPLATES = {
    "github_actions": "github_actions.yml.j2",
}

CIStatus = Literal["created", "updated", "skipped"]


class CIGeneratorError(Exception):
    """Raised when CI workflow generation fails."""


@dataclass(frozen=True)
class CIResult:
    """Outcome of a CI workflow generation run."""

    project_path: Path
    workflow_path: Path
    status: CIStatus


class CIGenerator:
    """Generate CI workflows from the configured integration provider."""

    def __init__(self, templates_dir: str | Path) -> None:
        self.templates_dir = Path(templates_dir)
        ci_templates = self.templates_dir / _CI_DIRECTORY

        if not ci_templates.is_dir():
            raise CIGeneratorError(
                f"CI templates not found: {ci_templates}"
            )

        self.environment = Environment(
            loader=FileSystemLoader(str(ci_templates)),
            undefined=StrictUndefined,
            keep_trailing_newline=True,
            trim_blocks=True,
            lstrip_blocks=True,
            autoescape=False,
        )

    @staticmethod
    def project_name(project_path: str | Path) -> str:
        """Return the project name from pyproject.toml or the directory."""
        return infer_project_name(project_path)

    def generate(
        self,
        project_path: str | Path,
        config: StandardsConfig,
        force: bool = False,
    ) -> CIResult:
        """Generate the configured CI workflow for a project."""
        root = Path(project_path).resolve()

        if not root.is_dir():
            raise CIGeneratorError(
                f"Project directory not found: {root}"
            )

        workflow_path = self._resolve_path(
            root,
            config.ci.workflow_file,
        )
        existed = workflow_path.exists()

        if existed and not force:
            return CIResult(
                project_path=root,
                workflow_path=workflow_path,
                status="skipped",
            )

        template_name = _CI_TEMPLATES.get(config.ci.provider)

        if template_name is None:
            raise CIGeneratorError(
                f"Unsupported CI provider: {config.ci.provider}"
            )

        content = self._render(
            template_name,
            {
                "project_name": self.project_name(root),
                "python_versions": config.ci.python_versions,
                "matrix_python_version": "${{ matrix.python-version }}",
                "run_quality": config.ci.run_quality,
            },
        )
        self._write(workflow_path, content)

        return CIResult(
            project_path=root,
            workflow_path=workflow_path,
            status="updated" if existed else "created",
        )

    def _render(self, template_name: str, context: dict[str, Any]) -> str:
        try:
            template = self.environment.get_template(template_name)
            return template.render(**context)
        except TemplateError as exc:
            raise CIGeneratorError(
                f"Unable to render CI template '{template_name}': {exc}"
            ) from exc

    @staticmethod
    def _write(target: Path, content: str) -> None:
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        except OSError as exc:
            raise CIGeneratorError(
                f"Unable to write CI workflow {target}: {exc}"
            ) from exc

    @staticmethod
    def _resolve_path(root: Path, relative_path: str) -> Path:
        target = (root / relative_path).resolve()

        if not target.is_relative_to(root):
            raise CIGeneratorError(
                f"CI workflow path escapes project directory: {relative_path}"
            )

        return target
