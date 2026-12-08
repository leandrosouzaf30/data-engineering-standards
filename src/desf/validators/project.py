
from dataclasses import dataclass, field
from pathlib import Path

from desf.core.schemas import StandardsConfig


@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_project(
    project_path: str | Path,
    config: StandardsConfig,
) -> ValidationReport:
    root = Path(project_path)
    report = ValidationReport()

    if not root.is_dir():
        report.errors.append(f"Project directory not found: {root}")
        return report

    # Structural validation
    for filename in config.project.required_files:
        if not (root / filename).is_file():
            report.errors.append(f"Required file missing: {filename}")

    for directory in config.project.required_directories:
        if not (root / directory).is_dir():
            report.errors.append(f"Required directory missing: {directory}")

    source_path = root / "src"
    source_exists = source_path.is_dir()

    # Modular architecture validation
    if config.architecture.require_modular_structure and source_exists:
        packages = [
            path
            for path in source_path.iterdir()
            if path.is_dir() and (path / "__init__.py").is_file()
        ]

        if not packages:
            report.errors.append("No Python package found inside src/")

        root_python_files = list(source_path.glob("*.py"))

        if root_python_files:
            report.errors.append(
                "Python modules must be organized inside packages under src/"
            )

    # Separation of concerns validation
    if config.architecture.require_separation_of_concerns and source_exists:
        test_files = list(source_path.rglob("test_*.py"))

        if test_files:
            report.errors.append("Test files must be located outside src/")

        config_files = list(source_path.rglob("*.yaml")) + list(
            source_path.rglob("*.yml")
        )

        if config_files:
            report.errors.append(
                "Configuration YAML files must be located outside src/"
            )

    return report
