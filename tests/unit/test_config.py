
from pathlib import Path

import pytest
from pydantic import ValidationError

from desf.core.config import (
    ConfigFileError,
    ConfigFileNotFoundError,
    ConfigValidationError,
    load_config,
)
from desf.core.schemas import (
    CIConfig,
    DocumentationConfig,
    DocumentationFileConfig,
    QualityConfig,
    QualityToolConfig,
)

VALID_CONFIG = """
framework:
  name: Data Engineering Standards
  version: "0.1.0"

project:
  required_files:
    - README.md
    - pyproject.toml
  required_directories:
    - src
    - tests

quality:
  required_tools:
    - ruff
    - pytest

architecture:
  require_modular_structure: true
  require_separation_of_concerns: true

security:
  prohibit_hardcoded_credentials: true
  require_environment_configuration: true

documentation:
  required_files:
    - docs/architecture.md
"""


def create_config_file(
    tmp_path: Path,
    content: str,
) -> Path:
    config_path = tmp_path / "config.yaml"
    config_path.write_text(content, encoding="utf-8")
    return config_path


def test_load_valid_config(tmp_path: Path) -> None:
    config_path = create_config_file(tmp_path, VALID_CONFIG)

    config = load_config(config_path)

    assert config.framework.name == "Data Engineering Standards"
    assert config.framework.version == "0.1.0"
    assert "ruff" in config.quality.required_tools
    assert config.quality.tools == []
    assert config.quality.timeout_seconds == 120
    assert config.documentation.generated_files == []
    assert config.documentation.compliance_report == (
        "docs/compliance-report.md"
    )
    assert config.ci.provider == "github_actions"
    assert config.ci.workflow_file == ".github/workflows/ci.yml"
    assert config.ci.python_versions == ["3.11", "3.12"]
    assert config.ci.run_quality is True


def test_file_not_found(tmp_path: Path) -> None:
    config_path = tmp_path / "missing.yaml"

    with pytest.raises(ConfigFileNotFoundError):
        load_config(config_path)


def test_invalid_yaml(tmp_path: Path) -> None:
    invalid_yaml = """
    framework:
      name: [invalid yaml
    """

    config_path = create_config_file(tmp_path, invalid_yaml)

    with pytest.raises(ConfigFileError):
        load_config(config_path)


def test_missing_required_field(tmp_path: Path) -> None:
    invalid_config = """
framework:
  name: Data Engineering Standards
"""

    config_path = create_config_file(tmp_path, invalid_config)

    with pytest.raises(ConfigValidationError):
        load_config(config_path)


def test_unknown_field_is_rejected(tmp_path: Path) -> None:
    invalid_config = VALID_CONFIG + """
unknown_section:
  enabled: true
"""

    config_path = create_config_file(tmp_path, invalid_config)

    with pytest.raises(ConfigValidationError):
        load_config(config_path)


def test_quality_tool_command_must_not_be_empty() -> None:
    with pytest.raises(ValidationError):
        QualityToolConfig(name="empty", command=[])


def test_quality_tool_arguments_must_not_be_empty() -> None:
    with pytest.raises(ValidationError):
        QualityToolConfig(name="empty", command=["ruff", ""])


def test_quality_timeout_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        QualityConfig(required_tools=[], timeout_seconds=0)


def test_documentation_generation_defaults() -> None:
    config = DocumentationConfig(required_files=[])

    assert config.generated_files == []
    assert config.compliance_report == "docs/compliance-report.md"


def test_documentation_file_path_must_not_be_empty() -> None:
    with pytest.raises(ValidationError):
        DocumentationFileConfig(path="", template="architecture.md")


def test_documentation_file_template_must_not_be_empty() -> None:
    with pytest.raises(ValidationError):
        DocumentationFileConfig(path="docs/architecture.md", template="")


def test_ci_python_versions_must_not_be_empty() -> None:
    with pytest.raises(ValidationError):
        CIConfig(python_versions=[])


def test_ci_python_versions_must_not_contain_empty_values() -> None:
    with pytest.raises(ValidationError):
        CIConfig(python_versions=["3.11", ""])


def test_ci_workflow_file_must_not_be_empty() -> None:
    with pytest.raises(ValidationError):
        CIConfig(workflow_file="")


def test_ci_provider_must_be_supported() -> None:
    with pytest.raises(ValidationError):
        CIConfig(provider="gitlab_ci")
