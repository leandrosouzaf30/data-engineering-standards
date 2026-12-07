
from pathlib import Path

import pytest

from desf.core.config import (
    ConfigFileError,
    ConfigFileNotFoundError,
    ConfigValidationError,
    load_config,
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
