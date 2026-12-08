from desf.core.config import load_config
from desf.resources import standards_file
from desf.validators.quality import validate_quality


def create_pyproject(tmp_path, content: str) -> None:
    (tmp_path / "pyproject.toml").write_text(content, encoding="utf-8")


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
