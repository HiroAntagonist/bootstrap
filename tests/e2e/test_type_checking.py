# ABOUTME: End-to-end tests for strict type checking in generated projects.
# ABOUTME: Checks that valid code passes without warnings and that type errors fail.

import subprocess

import pytest

from bootstrap.cli import app


@pytest.fixture
def check_types(project):
    """Return a function that runs a type checking command and returns its exit code, output, and warnings."""

    def check(*command):
        result = subprocess.run(command, cwd=project, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    return check


def test_generated_project_passes_without_warnings(runner, project, check_types):
    result = runner.invoke(app, ["add", "package", "my-lib", "--type", "python"])
    assert result.exit_code == 0, result.stdout

    exit_code, output, warnings = check_types("task", "typecheck")

    assert exit_code == 0, output + warnings
    assert "Success: no issues found" in output
    assert "pyproject.toml:" not in output + warnings


def test_untyped_function_fails(project, check_types):
    main = project / "apps/cli/src/cli/main.py"
    main.write_text(main.read_text() + "\n\ndef untyped(value):\n    return value\n")

    exit_code, output, _ = check_types("task", "typecheck")

    assert exit_code != 0
    assert "Function is missing a type annotation" in output


def test_client_types_are_visible_to_code_that_imports_it(check_types):
    """Editors and single-app checks only read the types of installed packages that declare them."""
    exit_code, output, warnings = check_types("uv", "run", "mypy", "apps/cli/src")

    assert exit_code == 0, output + warnings
