from typer.testing import CliRunner

from desf import __version__
from desf.cli.main import app

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert f"DESF version {__version__}" in result.output


def test_info():
    result = runner.invoke(app, ["info"])

    assert result.exit_code == 0
    assert "Data Engineering Standards Framework" in result.output


def test_generate_project(tmp_path):
    result = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )

    assert result.exit_code == 0
    assert (tmp_path / "cli_project").is_dir()
    assert "Project created" in result.output


def test_generate_invalid_name(tmp_path):
    result = runner.invoke(
        app,
        ["generate", "123-invalid", "--destination", str(tmp_path)],
    )

    assert result.exit_code == 1
    assert "Error" in result.output


def test_validate_compliant_project(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0

    result = runner.invoke(
        app,
        ["validate", str(tmp_path / "cli_project")],
    )

    assert result.exit_code == 0
    assert "compliant" in result.output


def test_validate_non_compliant_project(tmp_path):
    result = runner.invoke(app, ["validate", str(tmp_path)])

    assert result.exit_code == 1
    assert "Non-conformities" in result.output