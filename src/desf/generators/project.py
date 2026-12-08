
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined


class ProjectGeneratorError(Exception):
    """Raised when project generation fails."""


class ProjectGenerator:
    """Generate standardized data engineering projects."""

    def __init__(self, templates_dir: str | Path) -> None:
        self.templates_dir = Path(templates_dir)

        if not self.templates_dir.is_dir():
            raise ProjectGeneratorError(
                f"Templates directory not found: {self.templates_dir}"
            )

        self.environment = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            undefined=StrictUndefined,
            keep_trailing_newline=True,
            autoescape=False,
        )

    @staticmethod
    def validate_project_name(name: str) -> str:
        """Validate and normalize a Python project name."""
        normalized = name.strip().lower().replace("-", "_")

        if not re.fullmatch(r"[a-z_][a-z0-9_]*", normalized):
            raise ProjectGeneratorError(
                "Invalid project name. Use letters, numbers and underscores."
            )

        return normalized

    def generate(
        self,
        project_name: str,
        destination: str | Path,
    ) -> Path:
        """Generate a project from the python_pipeline template."""
        normalized_name = self.validate_project_name(project_name)
        destination_path = Path(destination).resolve()
        project_path = destination_path / normalized_name

        if project_path.exists():
            raise ProjectGeneratorError(
                f"Project directory already exists: {project_path}"
            )

        template_path = self.templates_dir / "python_pipeline"

        if not template_path.is_dir():
            raise ProjectGeneratorError(
                f"Project template not found: {template_path}"
            )

        try:
            for template_file in template_path.rglob("*.j2"):
                relative_path = template_file.relative_to(template_path)
                output_relative_path = Path(
                    self.environment.from_string(
                        str(relative_path)[:-3]
                    ).render(project_name=normalized_name)
                )

                output_file = project_path / output_relative_path
                output_file.parent.mkdir(parents=True, exist_ok=True)

                template = self.environment.get_template(
                    f"python_pipeline/{relative_path.as_posix()}"
                )

                content = template.render(
                    project_name=normalized_name,
                )

                output_file.write_text(content, encoding="utf-8")

        except Exception as exc:
            if project_path.exists():
                import shutil

                shutil.rmtree(project_path)

            raise ProjectGeneratorError(
                f"Unable to generate project: {exc}"
            ) from exc

        return project_path
