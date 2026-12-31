# ABOUTME: Shared fixtures for end-to-end tests of generated projects.
# ABOUTME: Generates a project per backend and runs real commands inside it.

import subprocess

import pytest

from bootstrap.cli import app


@pytest.fixture(params=["python", "go"])
def project(request, runner, temp_workspace, monkeypatch):
    """Generate a project for each backend and make it the current directory."""
    result = runner.invoke(app, ["init", "my-app", "--backend", request.param])
    assert result.exit_code == 0, result.stdout
    project_root = temp_workspace / "my-app"
    monkeypatch.chdir(project_root)
    return project_root


@pytest.fixture
def run():
    """Return a function that runs a command, failing the test with its full output if it exits non-zero."""

    def run_command(*command, cwd):
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
        assert result.returncode == 0, f"{' '.join(command)} failed:\n{result.stdout}\n{result.stderr}"
        return result.stdout

    return run_command
