
from pathlib import Path

from desf.core.schemas import StandardsConfig
from desf.validators.report import ValidationReport


def validate_documentation(
    project_path: str | Path,
    config: StandardsConfig,
) -> ValidationReport:
    root = Path(project_path)
    report = ValidationReport()

    if not root.is_dir():
        report.errors.append(f"Project directory not found: {root}")
        return report

    for filename in config.documentation.required_files:
        if not (root / filename).is_file():
            report.errors.append(
                f"Required documentation missing: {filename}"
            )

    return report
