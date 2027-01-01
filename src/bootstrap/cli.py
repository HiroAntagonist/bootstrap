# ABOUTME: Entry point of the bootstrap command line tool.
# ABOUTME: Registers the init, add, doctor, and version commands.

from importlib.metadata import version as installed_version

import typer
from rich.console import Console
from bootstrap.commands import doctor, init, add

app = typer.Typer(
    name="bootstrap",
    help="SaaS Scaffolding Tool",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()

# Register subcommands
app.command(name="doctor")(doctor.check_tools)
app.command(name="init")(init.init_project)
app.add_typer(add.app, name="add")


def main() -> None:
    """Entry point for the CLI."""
    app()


@app.command()
def version() -> None:
    """Show version."""
    console.print(f"Bootstrap CLI v{installed_version('bootstrap')}", highlight=False)


if __name__ == "__main__":
    main()
