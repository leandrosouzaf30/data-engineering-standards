
from desf.validators.security import validate_security


def test_detect_hardcoded_token(tmp_path) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'api_key = "abc123secret"\n',
        encoding="utf-8",
    )

    report = validate_security(tmp_path)

    assert report.is_valid is False
    assert any(
        "Possible hardcoded credential" in error
        for error in report.errors
    )


def test_allow_environment_variable(tmp_path) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'api_key = os.getenv("API_KEY")\n',
        encoding="utf-8",
    )

    report = validate_security(tmp_path)

    assert report.is_valid is True
    assert report.errors == []


def test_ignore_placeholder_value(tmp_path) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'api_key = "your_api_key"\n',
        encoding="utf-8",
    )

    report = validate_security(tmp_path)

    assert report.is_valid is True


def test_missing_project_directory(tmp_path) -> None:
    project = tmp_path / "missing"

    report = validate_security(project)

    assert report.is_valid is False
    assert any(
        "Project directory not found" in error
        for error in report.errors
    )


def test_security_checks_disabled(tmp_path) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'password = "example-secret"\n',
        encoding="utf-8",
    )

    report = validate_security(
        tmp_path,
        prohibit_hardcoded_credentials=False,
        require_environment_configuration=False,
    )

    assert report.is_valid is True
    assert report.errors == []
