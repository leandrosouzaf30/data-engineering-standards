import shutil
import sys

import pytest

from desf.core.config import load_config
from desf.core.schemas import (
    DocumentationConfig,
    DocumentationFileConfig,
    QualityToolConfig,
)
from desf.documentation import (
    DocumentationGenerator,
    DocumentationGeneratorError,
)
from desf.generators.project import ProjectGenerator
from desf.resources import standards_file, templates_dir


def generate_project(tmp_path):
    return ProjectGenerator(templates_dir()).generate(
        project_name="documented_pipeline",
        destination=tmp_path,
    )


def with_documentation(config, documentation):
    return config.model_copy(update={"documentation": documentation})


def with_quality_tool(config, command):
    quality = config.quality.model_copy(
        update={
            "required_tools": [],
            "tools": [QualityToolConfig(name="demo", command=command)],
            "timeout_seconds": 30,
        }
    )
    return config.model_copy(update={"quality": quality})


def test_generates_missing_documentation_files(tmp_path) -> None:
    config = load_config(standards_file())
    project = generate_project(tmp_path)
    shutil.rmtree(project / "docs")

    result = DocumentationGenerator(templates_dir()).generate(
        project,
        config,
    )

    architecture = project / "docs" / "architecture.md"
    getting_started = project / "docs" / "getting-started.md"

    assert set(result.created) == {architecture, getting_started}
    assert result.updated == ()
    assert result.skipped == ()
    assert architecture.is_file()
    assert getting_started.is_file()
    assert "documented_pipeline" in architecture.read_text(encoding="utf-8")
    assert "desf validate . --quality" in getting_started.read_text(
        encoding="utf-8"
    )
    assert result.compliance_report.is_file()
    assert "Conforme" in result.compliance_report.read_text(
        encoding="utf-8"
    )
    assert result.validation.is_valid is True


def test_existing_documentation_is_not_overwritten_by_default(
    tmp_path,
) -> None:
    config = load_config(standards_file())
    project = generate_project(tmp_path)
    architecture = project / "docs" / "architecture.md"
    architecture.write_text("# Documento próprio\n", encoding="utf-8")

    result = DocumentationGenerator(templates_dir()).generate(
        project,
        config,
    )

    assert architecture in result.skipped
    assert architecture.read_text(encoding="utf-8") == "# Documento próprio\n"


def test_force_overwrites_existing_documentation(tmp_path) -> None:
    config = load_config(standards_file())
    project = generate_project(tmp_path)
    architecture = project / "docs" / "architecture.md"
    architecture.write_text("# Documento próprio\n", encoding="utf-8")

    result = DocumentationGenerator(templates_dir()).generate(
        project,
        config,
        force=True,
    )

    assert architecture in result.updated
    assert "Documento padronizado" in architecture.read_text(
        encoding="utf-8"
    )


def test_missing_project_directory_raises(tmp_path) -> None:
    config = load_config(standards_file())
    generator = DocumentationGenerator(templates_dir())

    with pytest.raises(DocumentationGeneratorError):
        generator.generate(tmp_path / "missing", config)


def test_missing_documentation_templates_raises(tmp_path) -> None:
    with pytest.raises(DocumentationGeneratorError):
        DocumentationGenerator(tmp_path)


def test_project_name_falls_back_to_directory_name(tmp_path) -> None:
    project = tmp_path / "sample_project"
    project.mkdir()

    assert (
        DocumentationGenerator.project_name(project) == "sample_project"
    )


def test_project_name_is_read_from_pyproject(tmp_path) -> None:
    project = generate_project(tmp_path)

    assert (
        DocumentationGenerator.project_name(project)
        == "documented_pipeline"
    )


def test_compliance_report_lists_non_conformities(tmp_path) -> None:
    config = load_config(standards_file())
    project = tmp_path / "incomplete_project"
    project.mkdir()

    result = DocumentationGenerator(templates_dir()).generate(
        project,
        config,
    )

    report = result.compliance_report.read_text(encoding="utf-8")

    assert result.validation.is_valid is False
    assert "Não conforme" in report
    assert "Required file missing: README.md" in report


def test_quality_execution_is_recorded_in_report(tmp_path) -> None:
    config = with_quality_tool(
        load_config(standards_file()),
        [sys.executable, "-c", "print('boom'); raise SystemExit(2)"],
    )
    project = generate_project(tmp_path)

    result = DocumentationGenerator(templates_dir()).generate(
        project,
        config,
        run_quality=True,
    )

    report = result.compliance_report.read_text(encoding="utf-8")

    assert "**Quality gates executados:** Sim" in report
    assert "Quality tool 'demo' failed (exit code 2)" in report


def test_missing_generated_template_does_not_write_partial_files(
    tmp_path,
) -> None:
    config = load_config(standards_file())
    documentation = DocumentationConfig(
        required_files=[],
        generated_files=[
            DocumentationFileConfig(
                path="docs/missing.md",
                template="missing.md.j2",
            )
        ],
    )
    project = tmp_path / "project"
    project.mkdir()

    with pytest.raises(DocumentationGeneratorError):
        DocumentationGenerator(templates_dir()).generate(
            project,
            with_documentation(config, documentation),
        )

    assert not (project / "docs" / "missing.md").exists()


def test_documentation_path_must_stay_inside_project(tmp_path) -> None:
    config = load_config(standards_file())
    documentation = DocumentationConfig(
        required_files=[],
        generated_files=[
            DocumentationFileConfig(
                path="../outside.md",
                template="architecture.md.j2",
            )
        ],
    )
    project = tmp_path / "project"
    project.mkdir()

    with pytest.raises(DocumentationGeneratorError):
        DocumentationGenerator(templates_dir()).generate(
            project,
            with_documentation(config, documentation),
        )
