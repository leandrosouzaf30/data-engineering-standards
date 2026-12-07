
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from desf.core.schemas import StandardsConfig


class ConfigFileNotFoundError(Exception):
    """Raised when the configuration file does not exist."""


class ConfigFileError(Exception):
    """Raised when the configuration file cannot be read."""


class ConfigValidationError(Exception):
    """Raised when configuration data is invalid."""


def load_config(config_path: str | Path) -> StandardsConfig:
    """
    Load and validate a YAML configuration file.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        A validated StandardsConfig instance.

    Raises:
        ConfigFileNotFoundError: If the file does not exist.
        ConfigFileError: If the YAML cannot be parsed or read.
        ConfigValidationError: If the data does not match the schema.
    """
    path = Path(config_path)

    if not path.is_file():
        raise ConfigFileNotFoundError(
            f"Configuration file not found: {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            data: Any = yaml.safe_load(file)
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigFileError(
            f"Unable to read configuration file: {path}"
        ) from exc

    try:
        return StandardsConfig.model_validate(data)
    except ValidationError as exc:
        raise ConfigValidationError(
            f"Invalid configuration file: {path}\n{exc}"
        ) from exc
