
from pathlib import Path

import pytest

from desf.generators.project import (
    ProjectGenerator,
    ProjectGeneratorError,
)


def test_project_name_validation() -> None:
    result = ProjectGenerator.validate_project_name("Meu-Pipeline")

    assert result == "meu_pipeline"


def test_invalid_project_name() -> None:
    with pytest.raises(ProjectGeneratorError):
        ProjectGenerator.validate_project_name("123-projeto")


def test_templates_directory_not_found(tmp_path: Path) -> None:
    templates_dir = tmp_path / "missing"

    with pytest.raises(ProjectGeneratorError):
        ProjectGenerator(templates_dir)


def test_generate_project(tmp_path: Path) -> None:
    templates_dir = tmp_path / "templates"
    project_template = templates_dir / "python_pipeline"
    project_template.mkdir(parents=True)

    template_file = project_template / "README.md.j2"
    template_file.write_text(
        "# {{ project_name }}",
        encoding="utf-8",
    )

    generator = ProjectGenerator(templates_dir)

    project_path = generator.generate(
        project_name="meu_pipeline",
        destination=tmp_path,
    )

    assert project_path.exists()
    assert (project_path / "README.md").exists()

    content = (project_path / "README.md").read_text(
        encoding="utf-8"
    )

    assert "# meu_pipeline" in content


def test_existing_project_is_not_overwritten(tmp_path: Path) -> None:
    templates_dir = tmp_path / "templates"
    project_template = templates_dir / "python_pipeline"
    project_template.mkdir(parents=True)

    destination = tmp_path / "projects"
    destination.mkdir()

    existing_project = destination / "meu_pipeline"
    existing_project.mkdir()

    generator = ProjectGenerator(templates_dir)

    with pytest.raises(ProjectGeneratorError):
        generator.generate("meu_pipeline", destination)
