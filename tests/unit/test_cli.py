import sys

import yaml
from typer.testing import CliRunner

from desf import __version__
from desf.cli.main import app
from desf.resources import standards_file

runner = CliRunner()


def create_quality_config(tmp_path, command: list[str]):
    data = yaml.safe_load(standards_file().read_text(encoding="utf-8"))
    data["quality"]["required_tools"] = []
    data["quality"]["tools"] = [{"name": "demo", "command": command}]
    data["quality"]["timeout_seconds"] = 30

    config_path = tmp_path / "standards.yaml"
    config_path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return config_path


def create_ci_config(tmp_path, **updates):
    data = yaml.safe_load(standards_file().read_text(encoding="utf-8"))
    data["ci"].update(updates)

    config_path = tmp_path / "standards_ci.yaml"
    config_path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return config_path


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


def test_validate_with_passing_quality_tool(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    config_path = create_quality_config(
        tmp_path,
        [sys.executable, "-c", "print('ok')"],
    )

    result = runner.invoke(
        app,
        [
            "validate",
            str(tmp_path / "cli_project"),
            "--config",
            str(config_path),
            "--quality",
        ],
    )

    assert result.exit_code == 0
    assert "compliant" in result.output


def test_validate_with_failing_quality_tool(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    config_path = create_quality_config(
        tmp_path,
        [sys.executable, "-c", "print('boom'); raise SystemExit(2)"],
    )

    result = runner.invoke(
        app,
        [
            "validate",
            str(tmp_path / "cli_project"),
            "--config",
            str(config_path),
            "--quality",
        ],
    )

    assert result.exit_code == 1
    assert "Quality tool 'demo' failed (exit code 2)" in result.output


def test_document_generates_compliance_report(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0

    result = runner.invoke(
        app,
        ["document", str(tmp_path / "cli_project")],
    )

    assert result.exit_code == 0
    assert "Compliance report" in result.output
    report = tmp_path / "cli_project" / "docs" / "compliance-report.md"
    assert report.is_file()
    assert "Conforme" in report.read_text(encoding="utf-8")


def test_document_non_compliant_project(tmp_path):
    result = runner.invoke(app, ["document", str(tmp_path)])

    assert result.exit_code == 1
    assert "Non-conformities" in result.output
    report = tmp_path / "docs" / "compliance-report.md"
    assert report.is_file()
    assert "Não conforme" in report.read_text(encoding="utf-8")


def test_document_with_failing_quality_tool(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    config_path = create_quality_config(
        tmp_path,
        [sys.executable, "-c", "print('boom'); raise SystemExit(2)"],
    )

    result = runner.invoke(
        app,
        [
            "document",
            str(tmp_path / "cli_project"),
            "--config",
            str(config_path),
            "--quality",
        ],
    )

    assert result.exit_code == 1
    report = tmp_path / "cli_project" / "docs" / "compliance-report.md"
    assert "Quality tool 'demo' failed (exit code 2)" in report.read_text(
        encoding="utf-8"
    )


def test_document_force_overwrites_existing_files(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    architecture = tmp_path / "cli_project" / "docs" / "architecture.md"
    architecture.write_text("# Documento próprio\n", encoding="utf-8")

    skipped = runner.invoke(
        app,
        ["document", str(tmp_path / "cli_project")],
    )

    assert skipped.exit_code == 0
    assert architecture.read_text(encoding="utf-8") == "# Documento próprio\n"

    forced = runner.invoke(
        app,
        ["document", str(tmp_path / "cli_project"), "--force"],
    )

    assert forced.exit_code == 0
    assert "Documento padronizado" in architecture.read_text(
        encoding="utf-8"
    )


def test_ci_generates_workflow(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0

    result = runner.invoke(
        app,
        ["ci", str(tmp_path / "cli_project")],
    )

    assert result.exit_code == 0
    assert "Created" in result.output
    workflow = (
        tmp_path / "cli_project" / ".github" / "workflows" / "ci.yml"
    )
    assert workflow.is_file()
    assert "ruff check ." in workflow.read_text(encoding="utf-8")


def test_ci_skips_existing_workflow(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    first = runner.invoke(app, ["ci", str(tmp_path / "cli_project")])
    assert first.exit_code == 0

    result = runner.invoke(
        app,
        ["ci", str(tmp_path / "cli_project")],
    )

    assert result.exit_code == 0
    assert "Skipped" in result.output


def test_ci_force_overwrites_workflow(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    workflow = (
        tmp_path / "cli_project" / ".github" / "workflows" / "ci.yml"
    )
    workflow.parent.mkdir(parents=True)
    workflow.write_text("name: Custom\n", encoding="utf-8")

    skipped = runner.invoke(
        app,
        ["ci", str(tmp_path / "cli_project")],
    )

    assert skipped.exit_code == 0
    assert workflow.read_text(encoding="utf-8") == "name: Custom\n"

    forced = runner.invoke(
        app,
        ["ci", str(tmp_path / "cli_project"), "--force"],
    )

    assert forced.exit_code == 0
    assert "Updated" in forced.output
    assert "name: CI - cli_project" in workflow.read_text(encoding="utf-8")


def test_ci_with_custom_config(tmp_path):
    generated = runner.invoke(
        app,
        ["generate", "cli_project", "--destination", str(tmp_path)],
    )
    assert generated.exit_code == 0
    config_path = create_ci_config(
        tmp_path,
        workflow_file=".github/workflows/custom.yml",
        run_quality=False,
    )

    result = runner.invoke(
        app,
        [
            "ci",
            str(tmp_path / "cli_project"),
            "--config",
            str(config_path),
        ],
    )

    assert result.exit_code == 0
    workflow = (
        tmp_path / "cli_project" / ".github" / "workflows" / "custom.yml"
    )
    assert workflow.is_file()
    assert "ruff check ." not in workflow.read_text(encoding="utf-8")


def test_ci_missing_project(tmp_path):
    result = runner.invoke(app, ["ci", str(tmp_path / "missing")])

    assert result.exit_code == 1
    assert "Error" in result.output