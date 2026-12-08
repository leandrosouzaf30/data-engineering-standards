"""Bundled standards and templates shipped with DESF."""

from importlib.resources import files
from pathlib import Path

__all__ = ["standards_file", "templates_dir"]


def standards_file(name: str = "default.yaml") -> Path:
    """Return the path to a standards file bundled with DESF."""
    return Path(str(files("desf.resources").joinpath("standards", name)))


def templates_dir() -> Path:
    """Return the path to the templates directory bundled with DESF."""
    return Path(str(files("desf.resources").joinpath("templates")))
