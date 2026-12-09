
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
from desf.documentation import (
    DocumentationGenerator,
    DocumentationGeneratorError,
)
from desf.generators.ci import CIGenerator, CIGeneratorError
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
def ci(
    project_path: Annotated[
        Path,
        typer.Argument(help="Path to the project to integrate."),
    ],
    config_path: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            help="Standards file. Defaults to the bundled standards.",
        ),
    ] = None,
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            help="Overwrite an existing CI workflow.",
        ),
    ] = False,
) -> None:
    """Generate a CI workflow for a project."""
    try:
        config = load_config(config_path or standards_file())
    except (
        ConfigFileNotFoundError,
        ConfigFileError,
        ConfigValidationError,
    ) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    try:
        result = CIGenerator(templates_dir()).generate(
            project_path,
            config,
            force=force,
        )
    except CIGeneratorError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    if result.status == "skipped":
        console.print(
            f"[yellow]Skipped:[/yellow] {result.workflow_path} "
            "(already exists)"
        )
        return

    label = "Created" if result.status == "created" else "Updated"
    console.print(f"[green]{label}:[/green] {result.workflow_path}")


@app.command()
def document(
    project_path: Annotated[
        Path,
        typer.Argument(help="Path to the project to document."),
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
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            help="Overwrite existing documentation files.",
        ),
    ] = False,
) -> None:
    """Generate standardized documentation for a project."""
    try:
        config = load_config(config_path or standards_file())
    except (
        ConfigFileNotFoundError,
        ConfigFileError,
        ConfigValidationError,
    ) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    try:
        result = DocumentationGenerator(templates_dir()).generate(
            project_path,
            config,
            run_quality=run_quality,
            force=force,
        )
    except DocumentationGeneratorError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    for path in result.created:
        console.print(f"[green]Created:[/green] {path}")

    for path in result.updated:
        console.print(f"[green]Updated:[/green] {path}")

    for path in result.skipped:
        console.print(
            f"[yellow]Skipped:[/yellow] {path} (already exists)"
        )

    console.print(
        f"[green]Compliance report:[/green] {result.compliance_report}"
    )

    if result.validation.is_valid:
        console.print(
            "[green]Project is compliant with DESF standards.[/green]"
        )
        return

    console.print("[red]Non-conformities found:[/red]")

    for error in result.validation.errors:
        console.print(f"  - {error}")

    raise typer.Exit(code=1)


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
