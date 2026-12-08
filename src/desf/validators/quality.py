
import re
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from desf.core.schemas import StandardsConfig
from desf.quality.engine import QualityToolResult, run_quality_tools
from desf.validators.report import ValidationReport

_REQUIREMENT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_MAX_SUMMARY_LENGTH = 200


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


def _summarize_output(output: str) -> str:
    """Return a short, single-line summary of a tool output."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]

    if not lines:
        return ""

    summary = " ".join(lines[-1].split())

    if len(summary) > _MAX_SUMMARY_LENGTH:
        return f"{summary[: _MAX_SUMMARY_LENGTH - 3]}..."

    return summary


def _quality_tool_errors(
    results: Sequence[QualityToolResult],
) -> list[str]:
    """Convert tool results into standardized validation errors."""
    errors: list[str] = []

    for result in results:
        if result.passed:
            continue

        if result.error is not None:
            message = f"Quality tool '{result.name}' {result.error}"
        else:
            summary = _summarize_output(result.output)
            message = (
                f"Quality tool '{result.name}' failed "
                f"(exit code {result.returncode})"
            )

            if summary:
                message = f"{message}: {summary}"

        if not message.endswith("."):
            message = f"{message}."

        errors.append(message)

    return errors


def _validate_declared_tools(
    root: Path,
    config: StandardsConfig,
    report: ValidationReport,
) -> None:
    pyproject_path = root / "pyproject.toml"

    if not pyproject_path.is_file():
        # Structural validation already reports the missing file.
        return

    try:
        with pyproject_path.open("rb") as file:
            data = tomllib.load(file)
    except (OSError, tomllib.TOMLDecodeError):
        report.errors.append(
            "Unable to read pyproject.toml for quality validation"
        )
        return

    declared = _declared_tools(data)

    for tool in config.quality.required_tools:
        if _normalize(tool) not in declared:
            report.errors.append(
                f"Required quality tool not declared: {tool}"
            )


def validate_quality(
    project_path: str | Path,
    config: StandardsConfig,
    run_tools: bool = False,
) -> ValidationReport:
    root = Path(project_path)
    report = ValidationReport()

    if not root.is_dir():
        report.errors.append(f"Project directory not found: {root}")
        return report

    if config.quality.required_tools:
        _validate_declared_tools(root, config, report)

    if run_tools and config.quality.tools:
        results = run_quality_tools(
            config.quality.tools,
            root,
            config.quality.timeout_seconds,
        )
        report.errors.extend(_quality_tool_errors(results))

    return report
