
import re
from pathlib import Path

from desf.validators.project import ValidationReport

SENSITIVE_ASSIGNMENT_PATTERN = re.compile(
    r"""(?i)\b(password|passwd|secret|token|api_key|access_key)\b
    \s*=\s*(['"])(?P<value>[^'"]+)\2""",
    re.VERBOSE,
)

SAFE_VALUES = {
    "your_password",
    "your_token",
    "your_api_key",
    "change_me",
    "changeme",
    "example",
    "placeholder",
}


def validate_security(
    project_path: str | Path,
    prohibit_hardcoded_credentials: bool = True,
    require_environment_configuration: bool = True,
) -> ValidationReport:
    root = Path(project_path)
    report = ValidationReport()

    if not root.is_dir():
        report.errors.append(f"Project directory not found: {root}")
        return report

    if not (
        prohibit_hardcoded_credentials
        or require_environment_configuration
    ):
        return report

    source_path = root / "src"

    if not source_path.is_dir():
        return report

    excluded_directories = {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "site-packages",
    }

    for file_path in source_path.rglob("*.py"):
        if any(part in excluded_directories for part in file_path.parts):
            continue

        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError:
            report.errors.append(
                f"Unable to read source file: {file_path.relative_to(root)}"
            )
            continue

        for match in SENSITIVE_ASSIGNMENT_PATTERN.finditer(content):
            value = match.group("value").strip()

            if value.lower() in SAFE_VALUES:
                continue

            report.errors.append(
                "Possible hardcoded credential found in "
                f"{file_path.relative_to(root)}. "
                "Use environment variables instead."
            )

    return report
