
import re
import tomllib
from pathlib import Path
from typing import Any

from desf.core.schemas import StandardsConfig
from desf.validators.report import ValidationReport

_REQUIREMENT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def _normalize(name: str) -> str:
    """Normalize a distribution or tool name."""
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirement_name(requirement: str) -> str:
    match = _REQUIREMENT_NAME.match(requirement.strip())

    if match is None:
        return ""

    return _normalize(match.group(0))


def _declared_tools(pyproject: dict[str, Any]) -> set[str]:
    tools: set[str] = set()

    project = pyproject.get("project")

    if isinstance(project, dict):
        dependencies = project.get("dependencies", [])

        if isinstance(dependencies, list):
            for dependency in dependencies:
                if isinstance(dependency, str):
                    tools.add(_requirement_name(dependency))

        optional = project.get("optional-dependencies")

        if isinstance(optional, dict):
            for group in optional.values():
                if isinstance(group, list):
                    for dependency in group:
                        if isinstance(dependency, str):
                            tools.add(_requirement_name(dependency))

    tool_table = pyproject.get("tool")

    if isinstance(tool_table, dict):
        for name in tool_table:
            tools.add(_normalize(name))

    return tools


def validate_quality(
    project_path: str | Path,
    config: StandardsConfig,
) -> ValidationReport:
    root = Path(project_path)
    report = ValidationReport()

    if not root.is_dir():
        report.errors.append(f"Project directory not found: {root}")
        return report

    if not config.quality.required_tools:
        return report

    pyproject_path = root / "pyproject.toml"

    if not pyproject_path.is_file():
        # Structural validation already reports the missing file.
        return report

    try:
        with pyproject_path.open("rb") as file:
            data = tomllib.load(file)
    except (OSError, tomllib.TOMLDecodeError):
        report.errors.append(
            "Unable to read pyproject.toml for quality validation"
        )
        return report

    declared = _declared_tools(data)

    for tool in config.quality.required_tools:
        if _normalize(tool) not in declared:
            report.errors.append(
                f"Required quality tool not declared: {tool}"
            )

    return report
