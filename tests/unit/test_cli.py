from typer.testing import CliRunner

from desf.cli.main import app

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert "DESF version 0.1.0" in result.output


def test_info():
    result = runner.invoke(app, ["info"])

    assert result.exit_code == 0
    assert "Data Engineering Standards Framework" in result.output