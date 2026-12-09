import pytest

from desf.core.config import load_config
from desf.generators.ci import CIGenerator, CIGeneratorError
from desf.generators.project import ProjectGenerator
from desf.resources import standards_file, templates_dir


def generate_project(tmp_path):
    return ProjectGenerator(templates_dir()).generate(
        project_name="ci_pipeline",
        destination=tmp_path,
    )


def with_ci(config, **updates):
    ci = config.ci.model_copy(update=updates)
    return config.model_copy(update={"ci": ci})


def test_generates_github_actions_workflow(tmp_path) -> None:
    config = load_config(standards_file())
    project = generate_project(tmp_path)

    result = CIGenerator(templates_dir()).generate(project, config)

    workflow = project / ".github" / "workflows" / "ci.yml"
    content = workflow.read_text(encoding="utf-8")

    assert result.status == "created"
    assert result.workflow_path == workflow
    assert workflow.is_file()
    assert "name: CI - ci_pipeline" in content
    assert 'python-version: ["3.11", "3.12"]' in content
    assert "python-version: ${{ matrix.python-version }}" in content
    assert "ruff check ." in content
    assert "mypy src" in content
    assert "pytest -v" in content


def test_generated_project_declares_mypy_for_ci(tmp_path) -> None:
    project = generate_project(tmp_path)

    pyproject = (project / "pyproject.toml").read_text(encoding="utf-8")

    assert '"mypy"' in pyproject


def test_quality_steps_can_be_disabled(tmp_path) -> None:
    config = with_ci(load_config(standards_file()), run_quality=False)
    project = generate_project(tmp_path)

    result = CIGenerator(templates_dir()).generate(project, config)
    content = result.workflow_path.read_text(encoding="utf-8")

    assert "ruff check ." not in content
    assert "mypy src" not in content
    assert "pytest -v" in content


def test_existing_workflow_is_not_overwritten_by_default(tmp_path) -> None:
    config = load_config(standards_file())
    project = generate_project(tmp_path)
    workflow = project / ".github" / "workflows" / "ci.yml"
    workflow.parent.mkdir(parents=True)
    workflow.write_text("name: Custom\n", encoding="utf-8")

    result = CIGenerator(templates_dir()).generate(project, config)

    assert result.status == "skipped"
    assert workflow.read_text(encoding="utf-8") == "name: Custom\n"


def test_force_overwrites_workflow(tmp_path) -> None:
    config = load_config(standards_file())
    project = generate_project(tmp_path)
    workflow = project / ".github" / "workflows" / "ci.yml"
    workflow.parent.mkdir(parents=True)
    workflow.write_text("name: Custom\n", encoding="utf-8")

    result = CIGenerator(templates_dir()).generate(
        project,
        config,
        force=True,
    )

    assert result.status == "updated"
    assert "name: CI - ci_pipeline" in workflow.read_text(encoding="utf-8")


def test_custom_workflow_file(tmp_path) -> None:
    config = with_ci(
        load_config(standards_file()),
        workflow_file=".github/workflows/quality.yml",
    )
    project = generate_project(tmp_path)

    result = CIGenerator(templates_dir()).generate(project, config)

    assert result.workflow_path == (
        project / ".github" / "workflows" / "quality.yml"
    )
    assert result.workflow_path.is_file()


def test_missing_project_directory_raises(tmp_path) -> None:
    config = load_config(standards_file())

    with pytest.raises(CIGeneratorError):
        CIGenerator(templates_dir()).generate(
            tmp_path / "missing",
            config,
        )


def test_missing_ci_templates_raises(tmp_path) -> None:
    with pytest.raises(CIGeneratorError):
        CIGenerator(tmp_path)


def test_workflow_path_must_stay_inside_project(tmp_path) -> None:
    config = with_ci(
        load_config(standards_file()),
        workflow_file="../ci.yml",
    )
    project = tmp_path / "project"
    project.mkdir()

    with pytest.raises(CIGeneratorError):
        CIGenerator(templates_dir()).generate(project, config)


def test_project_name_falls_back_to_directory_name(tmp_path) -> None:
    project = tmp_path / "sample_project"
    project.mkdir()

    assert CIGenerator.project_name(project) == "sample_project"
