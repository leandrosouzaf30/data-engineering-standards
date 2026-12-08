
import ast
import re
from pathlib import Path

from desf.validators.project import ValidationReport

SENSITIVE_NAME_PATTERN = re.compile(
    r"password|passwd|secret|token|api_?key|access_?key",
    re.IGNORECASE,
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


def _get_target_names(target: ast.expr) -> list[str]:
    """Return variable names assigned by an assignment target."""
    if isinstance(target, ast.Name):
        return [target.id]

    if isinstance(target, (ast.Tuple, ast.List)):
        names: list[str] = []

        for element in target.elts:
            names.extend(_get_target_names(element))

        return names

    return []


def _is_environment_lookup(value: ast.expr) -> bool:
    """Check whether an expression reads an environment variable."""
    if isinstance(value, ast.Call):
        function = value.func

        if (
            isinstance(function, ast.Attribute)
            and isinstance(function.value, ast.Name)
            and function.value.id == "os"
            and function.attr == "getenv"
        ):
            return True

        if (
            isinstance(function, ast.Attribute)
            and function.attr == "get"
            and isinstance(function.value, ast.Attribute)
            and function.value.attr == "environ"
            and isinstance(function.value.value, ast.Name)
            and function.value.value.id == "os"
        ):
            return True

    if isinstance(value, ast.Subscript):
        environment = value.value

        if (
            isinstance(environment, ast.Attribute)
            and environment.attr == "environ"
            and isinstance(environment.value, ast.Name)
            and environment.value.id == "os"
        ):
            return True

    return False


def _get_assignments(
    tree: ast.Module,
) -> list[tuple[str, ast.expr, int]]:
    """Return sensitive variable assignments and their line numbers."""
    assignments: list[tuple[str, ast.expr, int]] = []

    for node in ast.walk(tree):
        targets: list[ast.expr] = []
        value: ast.expr | None = None

        if isinstance(node, ast.Assign):
            targets = node.targets
            value = node.value

        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
            value = node.value

        if value is None:
            continue

        for target in targets:
            for name in _get_target_names(target):
                if (
                    SENSITIVE_NAME_PATTERN.search(name)
                    and isinstance(node, (ast.Assign, ast.AnnAssign))
                ):
                    assignments.append((name, value, node.lineno))

    return assignments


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
        relative_path = file_path.relative_to(root)

        if any(
            part in excluded_directories
            for part in relative_path.parts
        ):
            continue

        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError:
            report.errors.append(
                f"Unable to read source file: {relative_path}"
            )
            continue

        try:
            tree = ast.parse(content, filename=str(relative_path))
        except SyntaxError:
            report.errors.append(
                f"Unable to analyze Python syntax: {relative_path}"
            )
            continue

        for name, value, line_number in _get_assignments(tree):
            location = f"{relative_path}:{line_number}"

            
            is_environment_lookup = _is_environment_lookup(value)

            is_none = (
                isinstance(value, ast.Constant)
                and value.value is None
            )

            is_string = (
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
            )

            is_placeholder = (
                isinstance(value, ast.Constant)
                and isinstance(value.value, str)
                and value.value.lower() in SAFE_VALUES
            )

            if is_placeholder:
                continue

            if (
                prohibit_hardcoded_credentials
                and is_string
            ):
                report.errors.append(
                    f"Possible hardcoded credential in "
                    f"'{name}' at {location}."
                )

            if (
                require_environment_configuration
                and not is_environment_lookup
                and not is_none
            ):
                report.errors.append(
                    f"Sensitive configuration '{name}' at {location} "
                    "must use an environment variable."
                )


            if (
                prohibit_hardcoded_credentials
                and is_string
                and not is_placeholder
            ):
                report.errors.append(
                    f"Possible hardcoded credential in "
                    f"'{name}' at {location}."
                )

            if (
                require_environment_configuration
                and not is_environment_lookup
                and not is_none
            ):
                report.errors.append(
                    f"Sensitive configuration '{name}' at {location} "
                    "must use an environment variable."
                )

    return report
