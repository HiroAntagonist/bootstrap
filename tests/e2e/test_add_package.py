# ABOUTME: End-to-end tests for adding shared packages to a generated project.
# ABOUTME: Builds and imports the generated packages with the real uv and go toolchains.

import subprocess

import pytest

from bootstrap.cli import app

EQUIVALENT_NAMES = ["my-core-lib", "my_core_lib", "MyCoreLib"]


def run(*command, cwd):
    """Run a command, failing the test with its full output if it exits non-zero."""
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    assert result.returncode == 0, f"{' '.join(command)} failed:\n{result.stdout}\n{result.stderr}"
    return result.stdout


@pytest.fixture(params=["python", "go"])
def project(request, runner, temp_workspace, monkeypatch):
    """Generate a project for each backend and make it the current directory."""
    result = runner.invoke(app, ["init", "demo", "--backend", request.param])
    assert result.exit_code == 0, result.stdout
    project_root = temp_workspace / "demo"
    monkeypatch.chdir(project_root)
    return project_root


@pytest.mark.parametrize("name", EQUIVALENT_NAMES)
def test_python_package_builds_and_imports(runner, project, name):
    result = runner.invoke(app, ["add", "package", name, "--type", "python"])
    assert result.exit_code == 0, result.stdout

    assert (project / "packages/my-core-lib/src/my_core_lib/__init__.py").exists()
    run("uv", "build", "--package", "my-core-lib", cwd=project)
    run("uv", "run", "--package", "my-core-lib", "python", "-c", "import my_core_lib", cwd=project)


@pytest.mark.parametrize("name", EQUIVALENT_NAMES)
def test_go_package_compiles_and_workspace_syncs(runner, project, name):
    result = runner.invoke(app, ["add", "package", name, "--type", "go"])
    assert result.exit_code == 0, result.stdout

    package_dir = project / "packages/go/my-core-lib"
    assert (package_dir / "mycorelib.go").exists()
    assert run("go", "list", "-f", "{{.ImportPath}} {{.Name}}", cwd=package_dir).strip() == "my-core-lib mycorelib"
    run("go", "build", "./...", cwd=package_dir)
    run("uv", "sync", cwd=project)


@pytest.mark.parametrize("package_type", ["python", "go"])
def test_equivalent_name_is_rejected_as_duplicate(runner, project, package_type):
    first = runner.invoke(app, ["add", "package", "my-core-lib", "--type", package_type])
    assert first.exit_code == 0, first.stdout

    second = runner.invoke(app, ["add", "package", "MyCoreLib", "--type", package_type])
    assert second.exit_code == 1
    assert "already exists" in second.stdout
