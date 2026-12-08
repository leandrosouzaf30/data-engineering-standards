
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from desf import __version__
from desf.core.config import (
    ConfigFileError,
    ConfigFileNotFoundError,
    ConfigValidationError,
    load_config,
)
from desf.generators.project import (
    ProjectGenerator,
    ProjectGeneratorError,
)
from desf.resources import standards_file, templates_dir
from desf.validators.project import validate_project

app = typer.Typer(
    name="desf",
    help="Data Engineering Standards Framework",
)

console = Console()

DEFAULT_DESTINATION = Path("generated")


@app.command()
def version() -> None:
    """Display framework version."""
    console.print(f"[green]DESF version {__version__}[/green]")


@app.command()
def info() -> None:
    """Display framework information."""
    console.print("Data Engineering Standards Framework")
    console.print("Framework for data engineering standards.")


@app.command()
def generate(
    project_name: Annotated[
        str,
        typer.Argument(help="Name of the project to generate."),
    ],
    destination: Annotated[
        Path,
        typer.Option(
            "--destination",
            "-d",
            help="Directory where the project will be created.",
        ),
    ] = DEFAULT_DESTINATION,
) -> None:
    """Generate a new standardized project."""
    try:
        project_path = ProjectGenerator(templates_dir()).generate(
            project_name=project_name,
            destination=destination,
        )
    except ProjectGeneratorError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    console.print(f"[green]Project created:[/green] {project_path}")


@app.command()
def validate(
    project_path: Annotated[
        Path,
        typer.Argument(help="Path to the project to validate."),
    ],
    config_path: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            help="Standards file. Defaults to the bundled standards.",
        ),
    ] = None,
    run_quality: Annotated[
        bool,
        typer.Option(
            "--quality/--no-quality",
            help="Execute the configured quality tools.",
        ),
    ] = False,
) -> None:
    """Validate a project against the DESF standards."""
    try:
        config = load_config(config_path or standards_file())
    except (
        ConfigFileNotFoundError,
        ConfigFileError,
        ConfigValidationError,
    ) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    report = validate_project(project_path, config, run_quality=run_quality)

    if report.is_valid:
        console.print(
            "[green]Project is compliant with DESF standards.[/green]"
        )
        return

    console.print("[red]Non-conformities found:[/red]")

    for error in report.errors:
        console.print(f"  - {error}")

    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
