# ABOUTME: Checks that the tools generated projects need are installed and usable.
# ABOUTME: Reports each tool's status and exits with 1 if any check fails.

import shutil
import subprocess
import typer
from rich.console import Console
from rich.table import Table

console = Console()

REQUIRED_TOOLS = [
    ("uv", "Python package manager (https://astral.sh/uv)"),
    ("go", "Go programming language (https://go.dev)"),
    ("task", "Task runner (https://taskfile.dev)"),
    ("docker", "Container runtime"),
    ("gh", "GitHub CLI (https://cli.github.com)"),
]

DOCKER_TIMEOUT_SECONDS = 10

def is_docker_engine_running() -> bool:
    """Check the engine, which is separate from the docker command."""
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=DOCKER_TIMEOUT_SECONDS).returncode == 0
    except subprocess.TimeoutExpired:
        return False

def check_tools() -> None:
    """Check if all required tools are installed."""
    console.print("[bold]Checking environment...[/bold]")
    
    table = Table(title="Tool Status")
    table.add_column("Tool", style="cyan")
    table.add_column("Status", style="bold")
    table.add_column("Path", style="dim")
    
    all_ok = True
    
    for tool, desc in REQUIRED_TOOLS:
        path = shutil.which(tool)
        if path and tool == "docker" and not is_docker_engine_running():
            status = "[red]NOT RUNNING[/red]"
            path_str = "Start the Docker engine (for example, run 'colima start' or open Docker Desktop)"
            all_ok = False
        elif path:
            status = "[green]OK[/green]"
            path_str = path
        else:
            status = "[red]MISSING[/red]"
            path_str = f"Install from: {desc}"
            all_ok = False
            
        table.add_row(tool, status, path_str)
        
    console.print(table)
    
    if not all_ok:
        console.print("\n[red]Some tools are missing or not running. Please fix them to ensure full functionality.[/red]")
        raise typer.Exit(code=1)
    else:
        console.print("\n[green]All systems normal. You are ready to bootstrap![/green]")
