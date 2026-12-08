
from desf.core.config import load_config
from desf.validators.project import validate_project


def test_valid_project_structure(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    for directory in config.project.required_directories:
        (tmp_path / directory).mkdir()

    source_package = tmp_path / "src" / "example"
    source_package.mkdir(parents=True)
    (source_package / "__init__.py").touch()

    report = validate_project(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_missing_required_file(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    for directory in config.project.required_directories:
        (tmp_path / directory).mkdir()

    report = validate_project(tmp_path, config)

    assert report.is_valid is False
    assert any(
        "Required file missing" in error
        for error in report.errors
    )


def test_missing_required_directory(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    report = validate_project(tmp_path, config)

    assert report.is_valid is False
    assert any(
        "Required directory missing" in error
        for error in report.errors
    )


def test_project_directory_not_found(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    report = validate_project(
        tmp_path / "nonexistent",
        config,
    )

    assert report.is_valid is False
    assert any(
        "Project directory not found" in error
        for error in report.errors
    )


def test_valid_architecture(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()

    (tmp_path / "configs").mkdir()
    (tmp_path / "tests").mkdir()

    report = validate_project(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_missing_python_package(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    (tmp_path / "src").mkdir()
    (tmp_path / "configs").mkdir()
    (tmp_path / "tests").mkdir()

    report = validate_project(tmp_path, config)

    assert report.is_valid is False
    assert any(
        "No Python package found" in error
        for error in report.errors
    )


def test_python_file_outside_package(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "pipeline.py").touch()

    report = validate_project(tmp_path, config)

    assert any(
        "Python modules must be organized" in error
        for error in report.errors
    )


def test_test_file_inside_source(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()
    (package / "test_pipeline.py").touch()

    report = validate_project(tmp_path, config)

    assert any(
        "Test files must be located outside src" in error
        for error in report.errors
    )


def test_yaml_inside_source(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    package = tmp_path / "src" / "example"
    package.mkdir(parents=True)
    (package / "__init__.py").touch()
    (package / "config.yaml").touch()

    report = validate_project(tmp_path, config)

    assert any(
        "Configuration YAML files must be located outside src"
        in error
        for error in report.errors
    )

