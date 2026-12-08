
import typer
from rich.console import Console

from desf import __version__

app = typer.Typer(
    name="desf",
    help="Data Engineering Standards Framework",
)

console = Console()


@app.command()
def version() -> None:
    """Display framework version."""
    console.print(f"[green]DESF version {__version__}[/green]")


@app.command()
def info() -> None:
    """Display framework information."""
    console.print("Data Engineering Standards Framework")
    console.print("Framework for data engineering standards.")


if __name__ == "__main__":
    app()
