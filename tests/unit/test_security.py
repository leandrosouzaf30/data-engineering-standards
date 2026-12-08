
from desf.core.schemas import (
    ArchitectureConfig,
    DocumentationConfig,
    FrameworkConfig,
    ProjectConfig,
    QualityConfig,
    SecurityConfig,
    StandardsConfig,
)
from desf.validators.security import validate_security


def make_config(
    prohibit_hardcoded_credentials: bool = True,
    require_environment_configuration: bool = True,
) -> StandardsConfig:
    return StandardsConfig(
        framework=FrameworkConfig(name="test", version="0.0.0"),
        project=ProjectConfig(required_files=[], required_directories=[]),
        quality=QualityConfig(required_tools=[]),
        architecture=ArchitectureConfig(
            require_modular_structure=False,
            require_separation_of_concerns=False,
        ),
        security=SecurityConfig(
            prohibit_hardcoded_credentials=prohibit_hardcoded_credentials,
            require_environment_configuration=require_environment_configuration,
        ),
        documentation=DocumentationConfig(required_files=[]),
    )


def test_allow_environment_variable(tmp_path) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'api_key = os.getenv("API_KEY")\n',
        encoding="utf-8",
    )

    report = validate_security(tmp_path, make_config())

    assert report.is_valid is True
    assert report.errors == []


def test_ignore_placeholder_value(tmp_path) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'api_key = "your_api_key"\n',
        encoding="utf-8",
    )

    report = validate_security(tmp_path, make_config())

    assert report.is_valid is True


def test_detect_hardcoded_password_with_environment_configuration(
    tmp_path,
) -> None:
    source = tmp_path / "src"
    source.mkdir()

    (source / "settings.py").write_text(
        'password = "fixed-password"\n',
        encoding="utf-8",
    )

    report = validate_security(
        tmp_path,
        make_config(
            prohibit_hardcoded_credentials=False,
            require_environment_configuration=True,
        ),
    )

    assert report.is_valid is False

def create_project(tmp_path, content: str):
    source = tmp_path / "src"
    source.mkdir()
    (source / "settings.py").write_text(
        content,
        encoding="utf-8",
    )
    return tmp_path


def test_detect_hardcoded_token(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'api_key = "abc123secret"\n',
    )

    report = validate_security(project, make_config())

    assert report.is_valid is False
    assert any(
        "Possible hardcoded credential" in error
        for error in report.errors
    )


def test_hardcoded_credential_is_reported_once(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'password = "fixed-password"\n',
    )

    report = validate_security(project, make_config())

    assert report.errors == [
        (
            "Possible hardcoded credential in 'password' at "
            "src/settings.py:1."
        ),
        (
            "Sensitive configuration 'password' at src/settings.py:1 "
            "must use an environment variable."
        ),
    ]


def test_allow_os_getenv(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'import os\napi_key = os.getenv("API_KEY")\n',
    )

    report = validate_security(project, make_config())

    assert report.is_valid is True
    assert report.errors == []


def test_allow_os_environ_get(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'import os\npassword = os.environ.get("DB_PASSWORD")\n',
    )

    report = validate_security(project, make_config())

    assert report.is_valid is True
    assert report.errors == []


def test_allow_os_environ_subscript(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'import os\nsecret = os.environ["APP_SECRET"]\n',
    )

    report = validate_security(project, make_config())

    assert report.is_valid is True


def test_allow_placeholder_value(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'api_key = "your_api_key"\n',
    )

    report = validate_security(
        project,
        make_config(require_environment_configuration=False),
    )

    assert report.is_valid is True


def test_require_environment_configuration(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'password = "fixed-password"\n',
    )

    report = validate_security(
        project,
        make_config(
            prohibit_hardcoded_credentials=False,
            require_environment_configuration=True,
        ),
    )

    assert report.is_valid is False
    assert any(
        "must use an environment variable" in error
        for error in report.errors
    )


def test_allow_none_value(tmp_path) -> None:
    project = create_project(
        tmp_path,
        "password = None\n",
    )

    report = validate_security(project, make_config())

    assert report.is_valid is True


def test_ignore_non_sensitive_variables(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'project_name = "my-project"\n',
    )

    report = validate_security(project, make_config())

    assert report.is_valid is True


def test_missing_project_directory(tmp_path) -> None:
    project = tmp_path / "missing"

    report = validate_security(project, make_config())

    assert report.is_valid is False
    assert any(
        "Project directory not found" in error
        for error in report.errors
    )


def test_security_checks_disabled(tmp_path) -> None:
    project = create_project(
        tmp_path,
        'password = "example-secret"\n',
    )

    report = validate_security(
        project,
        make_config(
            prohibit_hardcoded_credentials=False,
            require_environment_configuration=False,
        ),
    )

    assert report.is_valid is True
    assert report.errors == []


def test_invalid_python_syntax(tmp_path) -> None:
    project = create_project(
        tmp_path,
        "password = (\n",
    )

    report = validate_security(project, make_config())

    assert report.is_valid is False
    assert any(
        "Unable to analyze Python syntax" in error
        for error in report.errors
    )
