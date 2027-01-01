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
    assert "0 errors, 0 warnings" in output
    assert "pyproject.toml" not in output + warnings


def test_untyped_functions_fail_in_every_app_service_and_package(runner, project, check_types):
    """The type checker succeeds when it finds no files, so each location needs an error to be found."""
    result = runner.invoke(app, ["add", "package", "my-lib", "--type", "python"])
    assert result.exit_code == 0, result.stdout
    sources = ["apps/cli/src/cli/main.py", "packages/my-lib/src/my_lib/__init__.py"]
    if (project / "services/backend/pyproject.toml").exists():
        sources.append("services/backend/src/backend/main.py")
    for source in sources:
        with (project / source).open("a") as file:
            file.write("\n\ndef untyped(value):\n    return value\n")

    exit_code, output, _ = check_types("task", "typecheck")

    assert exit_code != 0
    errors = [line for line in output.splitlines() if 'Type annotation is missing for parameter "value"' in line]
    for source in sources:
        assert any(source in error for error in errors), output


def test_client_types_are_visible_to_code_that_imports_it(check_types):
    """Editors and single-app checks only read the types of installed packages that declare them."""
    exit_code, output, warnings = check_types("uv", "run", "pyright", "apps/cli/src")

    assert exit_code == 0, output + warnings
