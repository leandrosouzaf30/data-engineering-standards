
from dataclasses import dataclass, field
from pathlib import Path

from desf.core.schemas import StandardsConfig


@dataclass
class ValidationReport:
    """Represent the result of a project validation."""

    errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return whether the project passed validation."""
        return not self.errors


def validate_project(
    project_path: str | Path,
    config: StandardsConfig,
) -> ValidationReport:
    """Validate project structure against configured standards."""
    root = Path(project_path)
    report = ValidationReport()

    if not root.is_dir():
        report.errors.append(
            f"Project directory not found: {root}"
        )
        return report

    for filename in config.project.required_files:
        if not (root / filename).is_file():
            report.errors.append(
                f"Required file missing: {filename}"
            )

    for directory in config.project.required_directories:
        if not (root / directory).is_dir():
            report.errors.append(
                f"Required directory missing: {directory}"
            )

    return report
