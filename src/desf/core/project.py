"""Helpers for identifying Python projects."""

import tomllib
from pathlib import Path
from typing import Any


def infer_project_name(project_path: str | Path) -> str:
    """Return the project name from pyproject.toml or the directory name."""
    root = Path(project_path)
    pyproject_path = root / "pyproject.toml"

    if pyproject_path.is_file():
        try:
            with pyproject_path.open("rb") as file:
                data: dict[str, Any] = tomllib.load(file)
        except (OSError, tomllib.TOMLDecodeError):
            data = {}

        project = data.get("project")

        if isinstance(project, dict):
            name = project.get("name")

            if isinstance(name, str) and name.strip():
                return name.strip()

    return root.name
