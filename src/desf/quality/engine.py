"""Execution engine for configured quality tools."""

import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from desf.core.schemas import QualityToolConfig

DEFAULT_TIMEOUT_SECONDS = 120

EXIT_NOT_INSTALLED = 127
EXIT_TIMEOUT = 124


@dataclass(frozen=True)
class QualityToolResult:
    """Outcome of running a single quality tool."""

    name: str
    command: tuple[str, ...]
    returncode: int
    output: str = ""
    error: str | None = None

    @property
    def passed(self) -> bool:
        """Return whether the tool finished successfully."""
        return self.returncode == 0 and self.error is None


def run_quality_tool(
    tool: QualityToolConfig,
    project_path: str | Path,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> QualityToolResult:
    """Run a single quality tool inside the project directory."""
    command = tuple(tool.command)

    if not command:
        return QualityToolResult(
            name=tool.name,
            command=command,
            returncode=EXIT_NOT_INSTALLED,
            error="has an empty command",
        )

    try:
        completed = subprocess.run(
            command,
            cwd=Path(project_path),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except FileNotFoundError:
        return QualityToolResult(
            name=tool.name,
            command=command,
            returncode=EXIT_NOT_INSTALLED,
            error="is not installed or not on PATH",
        )
    except subprocess.TimeoutExpired:
        return QualityToolResult(
            name=tool.name,
            command=command,
            returncode=EXIT_TIMEOUT,
            error=f"timed out after {timeout_seconds} seconds",
        )

    output = f"{completed.stdout or ''}{completed.stderr or ''}"

    return QualityToolResult(
        name=tool.name,
        command=command,
        returncode=completed.returncode,
        output=output,
    )


def run_quality_tools(
    tools: Sequence[QualityToolConfig],
    project_path: str | Path,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> list[QualityToolResult]:
    """Run every configured quality tool and collect their results."""
    return [
        run_quality_tool(tool, project_path, timeout_seconds)
        for tool in tools
    ]
