# ABOUTME: End-to-end tests that a generated project and its CI workflow work out of the box.
# ABOUTME: Runs the commands from the CI workflow inside the generated project.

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
    assert commands == ["task setup", "task test", "task test:e2e"]

    for command in commands:
        run(*command.split(), cwd=project)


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
