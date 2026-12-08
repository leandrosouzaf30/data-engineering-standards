import subprocess
import sys

from desf.core.schemas import QualityToolConfig
from desf.quality.engine import run_quality_tool, run_quality_tools

TIMEOUT_SECONDS = 30


def test_run_quality_tool_success(tmp_path) -> None:
    tool = QualityToolConfig(
        name="ok",
        command=[sys.executable, "-c", "print('ok')"],
    )

    result = run_quality_tool(tool, tmp_path, TIMEOUT_SECONDS)

    assert result.passed is True
    assert result.returncode == 0
    assert "ok" in result.output
    assert result.error is None


def test_run_quality_tool_failure(tmp_path) -> None:
    tool = QualityToolConfig(
        name="fail",
        command=[
            sys.executable,
            "-c",
            "print('boom'); raise SystemExit(3)",
        ],
    )

    result = run_quality_tool(tool, tmp_path, TIMEOUT_SECONDS)

    assert result.passed is False
    assert result.returncode == 3
    assert "boom" in result.output


def test_run_quality_tool_not_installed(tmp_path) -> None:
    tool = QualityToolConfig(
        name="missing",
        command=["desf-tool-that-does-not-exist"],
    )

    result = run_quality_tool(tool, tmp_path, TIMEOUT_SECONDS)

    assert result.passed is False
    assert result.returncode == 127
    assert result.error == "is not installed or not on PATH"


def test_run_quality_tool_timeout(tmp_path, monkeypatch) -> None:
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="slow", timeout=TIMEOUT_SECONDS)

    monkeypatch.setattr("desf.quality.engine.subprocess.run", fake_run)
    tool = QualityToolConfig(name="slow", command=["slow"])

    result = run_quality_tool(tool, tmp_path, TIMEOUT_SECONDS)

    assert result.passed is False
    assert result.returncode == 124
    assert result.error == f"timed out after {TIMEOUT_SECONDS} seconds"


def test_run_quality_tools_keeps_configured_order(tmp_path) -> None:
    tools = [
        QualityToolConfig(
            name="first",
            command=[sys.executable, "-c", "print('first')"],
        ),
        QualityToolConfig(
            name="second",
            command=[sys.executable, "-c", "print('second')"],
        ),
    ]

    results = run_quality_tools(tools, tmp_path, TIMEOUT_SECONDS)

    assert [result.name for result in results] == ["first", "second"]
    assert all(result.passed for result in results)
