"""Validation report shared by DESF validators."""

from dataclasses import dataclass, field


@dataclass
class ValidationReport:
    """Result of a validation run."""

    errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """Return whether no non-conformities were found."""
        return not self.errors
