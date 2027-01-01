# ABOUTME: End-to-end tests that a generated project and its CI workflow work out of the box.
# ABOUTME: Runs the commands from the CI workflow inside the generated project.

import re
import subprocess

import pytest
import yaml

from bootstrap.cli import app


@pytest.fixture
def workflow(project):
    # BaseLoader keeps the "on" key as a string instead of converting it to a boolean
    return yaml.load((project / ".github/workflows/ci.yml").read_text(), Loader=yaml.BaseLoader)


@pytest.fixture
def ci_steps(workflow):
    return workflow["jobs"]["test"]["steps"]


def test_ci_commands_pass_in_generated_project(project, run, ci_steps):
    commands = [step["run"] for step in ci_steps if "run" in step]
    assert commands == ["task setup", "task check:api", "task typecheck", "task test", "task test:e2e"]

    for command in commands:
        run(*command.split(), cwd=project)


@pytest.fixture
def docker():
    """Require a running Docker engine, because a skipped image test would look like a pass."""
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        pytest.fail("Docker is not running. Start it (for example, with 'colima start') and run the tests again.")


@pytest.mark.parametrize("backend", ["python", "go"])
def test_ci_image_commands_pass_in_generated_project(docker, runner, temp_workspace, run, backend):
    name = f"bootstrap-test-{backend}"
    result = runner.invoke(app, ["init", name, "--backend", backend])
    assert result.exit_code == 0, result.stdout
    project = temp_workspace / name
    steps = yaml.safe_load((project / ".github/workflows/ci.yml").read_text())["jobs"]["image"]["steps"]
    commands = [step["run"] for step in steps if "run" in step]
    assert commands == ["task docker:build", "task docker:test"]

    try:
        for command in commands:
            run(*command.split(), cwd=project)
    finally:
        subprocess.run(["docker", "image", "rm", "--force", f"{name}-backend"], capture_output=True)


def test_initial_commit_includes_locked_dependencies(project, run):
    """The backend image is built from the lockfile, so CI needs it from the first commit."""
    assert "uv.lock" in run("git", "ls-files", cwd=project).splitlines()
    run("uv", "lock", "--check", cwd=project)


def test_initial_commit_includes_editor_settings(project, run):
    """Everyone who clones the project gets the same editor setup."""
    committed = run("git", "ls-files", ".vscode", cwd=project).splitlines()

    assert committed == [".vscode/extensions.json", ".vscode/settings.json"]


def test_ci_installs_the_tools_the_backend_needs(project, ci_steps):
    actions = {step["uses"].split("@")[0] for step in ci_steps if "uses" in step}
    has_go_backend = (project / "services/backend/go.mod").exists()

    assert {"actions/checkout", "astral-sh/setup-uv", "go-task/setup-task"} <= actions
    assert ("actions/setup-go" in actions) == has_go_backend


def test_ci_tests_the_project_and_its_image(workflow):
    assert list(workflow["jobs"]) == ["test", "image"]


def test_initial_branch_triggers_ci(runner, temp_workspace, monkeypatch):
    """CI runs on main, whatever branch name git is configured to start with."""
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "init.defaultBranch")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "master")
    result = runner.invoke(app, ["init", "my-app", "--backend", "python"])
    assert result.exit_code == 0, result.stdout

    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=temp_workspace / "my-app", text=True)
    assert branch.strip() == "main"


def test_python_version_matches_backend_image(project, run):
    """Tests run on the Python version that is deployed, whatever else is installed."""
    version = (project / ".python-version").read_text().strip()
    assert run("uv", "run", "--no-project", "python", "--version", cwd=project).startswith(f"Python {version}.")

    dockerfile = (project / "services/backend/Dockerfile").read_text()
    image_versions = set(re.findall(r"^FROM python:([\d.]+)", dockerfile, flags=re.MULTILINE))
    has_python_backend = (project / "services/backend/pyproject.toml").exists()
    assert image_versions == ({version} if has_python_backend else set())
