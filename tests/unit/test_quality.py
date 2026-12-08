import subprocess
import sys

from desf.core.config import load_config
from desf.core.schemas import QualityToolConfig
from desf.generators.project import ProjectGenerator
from desf.resources import standards_file, templates_dir
from desf.validators.project import validate_project
from desf.validators.quality import validate_quality


def create_pyproject(tmp_path, content: str) -> None:
    (tmp_path / "pyproject.toml").write_text(content, encoding="utf-8")


def with_tools(config, tools, timeout_seconds: int = 30):
    quality = config.quality.model_copy(
        update={
            "tools": tools,
            "timeout_seconds": timeout_seconds,
        }
    )
    return config.model_copy(update={"quality": quality})


def test_required_tools_declared_as_dependencies(tmp_path) -> None:
    config = load_config(standards_file())
    create_pyproject(
        tmp_path,
        """
[project]
name = "example"
version = "0.1.0"

[project.optional-dependencies]
dev = ["ruff", "pytest"]
""",
    )

    report = validate_quality(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_required_tools_declared_as_tool_sections(tmp_path) -> None:
    config = load_config(standards_file())
    create_pyproject(
        tmp_path,
        """
[tool.ruff]
line-length = 88

[tool.pytest.ini_options]
testpaths = ["tests"]
""",
    )

    report = validate_quality(tmp_path, config)

    assert report.is_valid is True


def test_missing_required_tool(tmp_path) -> None:
    config = load_config(standards_file())
    create_pyproject(
        tmp_path,
        """
[project]
name = "example"
version = "0.1.0"
dependencies = ["ruff"]
""",
    )

    report = validate_quality(tmp_path, config)

    assert report.is_valid is False
    assert "Required quality tool not declared: pytest" in report.errors


def test_missing_pyproject_is_skipped(tmp_path) -> None:
    config = load_config(standards_file())

    report = validate_quality(tmp_path, config)

    assert report.is_valid is True


def test_invalid_pyproject(tmp_path) -> None:
    config = load_config(standards_file())
    create_pyproject(tmp_path, "not = [valid toml")

    report = validate_quality(tmp_path, config)

    assert report.is_valid is False
    assert (
        "Unable to read pyproject.toml for quality validation"
        in report.errors
    )


def test_missing_project_directory(tmp_path) -> None:
    config = load_config(standards_file())

    report = validate_quality(tmp_path / "missing", config)

    assert report.is_valid is False
    assert any(
        "Project directory not found" in error
        for error in report.errors
    )


def test_quality_tools_are_not_run_by_default(tmp_path) -> None:
    config = with_tools(
        load_config(standards_file()),
        [
            QualityToolConfig(
                name="demo",
                command=[sys.executable, "-c", "raise SystemExit(2)"],
            )
        ],
    )

    report = validate_quality(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_quality_tool_success(tmp_path) -> None:
    config = with_tools(
        load_config(standards_file()),
        [
            QualityToolConfig(
                name="demo",
                command=[sys.executable, "-c", "print('ok')"],
            )
        ],
    )

    report = validate_quality(tmp_path, config, run_tools=True)

    assert report.is_valid is True
    assert report.errors == []


def test_quality_tool_failure_is_standardized(tmp_path) -> None:
    config = with_tools(
        load_config(standards_file()),
        [
            QualityToolConfig(
                name="demo",
                command=[
                    sys.executable,
                    "-c",
                    "print('boom'); raise SystemExit(2)",
                ],
            )
        ],
    )

    report = validate_quality(tmp_path, config, run_tools=True)

    assert report.is_valid is False
    assert report.errors == [
        "Quality tool 'demo' failed (exit code 2): boom."
    ]


def test_quality_tool_not_installed(tmp_path) -> None:
    config = with_tools(
        load_config(standards_file()),
        [
            QualityToolConfig(
                name="missing",
                command=["desf-tool-that-does-not-exist"],
            )
        ],
    )

    report = validate_quality(tmp_path, config, run_tools=True)

    assert report.errors == [
        "Quality tool 'missing' is not installed or not on PATH."
    ]


def test_quality_tool_timeout(tmp_path, monkeypatch) -> None:
    def fake_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="slow", timeout=30)

    monkeypatch.setattr("desf.quality.engine.subprocess.run", fake_run)
    config = with_tools(
        load_config(standards_file()),
        [QualityToolConfig(name="slow", command=["slow"])],
    )

    report = validate_quality(tmp_path, config, run_tools=True)

    assert report.errors == [
        "Quality tool 'slow' timed out after 30 seconds."
    ]


def test_validate_project_runs_quality_tools_when_enabled(tmp_path) -> None:
    config = with_tools(
        load_config(standards_file()),
        [
            QualityToolConfig(
                name="demo",
                command=[
                    sys.executable,
                    "-c",
                    "print('boom'); raise SystemExit(2)",
                ],
            )
        ],
    )
    project = ProjectGenerator(templates_dir()).generate(
        project_name="quality_pipeline",
        destination=tmp_path,
    )

    report = validate_project(project, config, run_quality=True)

    assert "Quality tool 'demo' failed (exit code 2): boom." in report.errors


def test_validate_project_skips_quality_tools_by_default(tmp_path) -> None:
    config = with_tools(
        load_config(standards_file()),
        [
            QualityToolConfig(
                name="demo",
                command=[sys.executable, "-c", "raise SystemExit(2)"],
            )
        ],
    )
    project = ProjectGenerator(templates_dir()).generate(
        project_name="quality_pipeline",
        destination=tmp_path,
    )

    report = validate_project(project, config)

    assert report.is_valid is True
    assert report.errors == []
