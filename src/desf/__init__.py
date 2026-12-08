"""Data Engineering Standards Framework (DESF)."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("data-engineering-standards")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.0.0"

__all__ = ["__version__"]
