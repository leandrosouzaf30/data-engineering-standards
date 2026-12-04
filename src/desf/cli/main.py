
import typer
from rich.console import Console

app = typer.Typer(
    name="desf",
    help="Data Engineering Standards Framework",
)

console = Console()


@app.command()
def version() -> None:
    """Display framework version."""
    console.print("[green]DESF version 0.1.0[/green]")


@app.command()
def info() -> None:
    """Display framework information."""
    console.print("Data Engineering Standards Framework")
    console.print("Framework for data engineering standards.")


if __name__ == "__main__":
    app()
