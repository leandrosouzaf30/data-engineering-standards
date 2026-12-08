
from desf.core.config import load_config
from desf.validators.project import validate_project


def test_valid_project_structure(tmp_path) -> None:
    config = load_config("standards/default.yaml")

    for filename in config.project.required_files:
        (tmp_path / filename).touch()

    for directory in config.project.required_directories:
        (tmp_path / directory).mkdir()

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
