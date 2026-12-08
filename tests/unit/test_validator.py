
from desf.core.config import load_config
from desf.generators.project import ProjectGenerator
from desf.resources import standards_file, templates_dir
from desf.validators.project import validate_project, validate_structure


def test_valid_project_structure(tmp_path) -> None:
    config = load_config(standards_file())

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    for directory in config.project.required_directories:
        (tmp_path / directory).mkdir()

    source_package = tmp_path / "src" / "example"
    source_package.mkdir(parents=True)
    (source_package / "__init__.py").touch()

    report = validate_structure(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_missing_required_file(tmp_path) -> None:
    config = load_config(standards_file())

    for directory in config.project.required_directories:
        (tmp_path / directory).mkdir()

    report = validate_structure(tmp_path, config)

    assert report.is_valid is False
    assert any(
        "Required file missing" in error
        for error in report.errors
    )


def test_missing_required_directory(tmp_path) -> None:
    config = load_config(standards_file())

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    report = validate_structure(tmp_path, config)

    assert report.is_valid is False
    assert any(
        "Required directory missing" in error
        for error in report.errors
    )


def test_project_directory_not_found(tmp_path) -> None:
    config = load_config(standards_file())

    report = validate_structure(
        tmp_path / "nonexistent",
        config,
    )

    assert report.is_valid is False
    assert any(
        "Project directory not found" in error
        for error in report.errors
    )


def test_valid_architecture(tmp_path) -> None:
    config = load_config(standards_file())

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()

    (tmp_path / "configs").mkdir()
    (tmp_path / "tests").mkdir()

    report = validate_structure(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_missing_python_package(tmp_path) -> None:
    config = load_config(standards_file())

    (tmp_path / "src").mkdir()
    (tmp_path / "configs").mkdir()
    (tmp_path / "tests").mkdir()

    report = validate_structure(tmp_path, config)

    assert report.is_valid is False
    assert any(
        "No Python package found" in error
        for error in report.errors
    )


def test_python_file_outside_package(tmp_path) -> None:
    config = load_config(standards_file())

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "pipeline.py").touch()

    report = validate_structure(tmp_path, config)

    assert any(
        "Python modules must be organized" in error
        for error in report.errors
    )


def test_test_file_inside_source(tmp_path) -> None:
    config = load_config(standards_file())

    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()
    (package / "test_pipeline.py").touch()

    report = validate_structure(tmp_path, config)

    assert any(
        "Test files must be located outside src" in error
        for error in report.errors
    )


def test_yaml_inside_source(tmp_path) -> None:
    config = load_config(standards_file())

    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()
    (package / "config.yaml").touch()

    report = validate_structure(tmp_path, config)

    assert any(
        "Configuration YAML files must be located outside src"
        in error
        for error in report.errors
    )


def test_generated_project_is_fully_conformant(tmp_path) -> None:
    config = load_config(standards_file())

    project = ProjectGenerator(templates_dir()).generate(
        project_name="sample_pipeline",
        destination=tmp_path,
    )

    report = validate_project(project, config)

    assert report.is_valid is True
    assert report.errors == []

