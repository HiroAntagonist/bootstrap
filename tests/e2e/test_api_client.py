# ABOUTME: End-to-end tests for the API client package in generated projects.
# ABOUTME: Checks the client's dependencies and that the committed code matches the API specification.

import re
import subprocess

import yaml

CLIENT_SOURCE = "packages/my_app_api/src/my_app_api"


def test_cli_runs_without_development_dependencies(project, run):
    run("task", "setup", cwd=project)

    output = run("uv", "run", "--isolated", "--no-dev", "my-app-cli", "hello", cwd=project)

    assert "Hello from my-app CLI" in output


def test_initial_commit_includes_generated_client(project, run):
    committed = run("git", "ls-files", CLIENT_SOURCE, cwd=project).splitlines()

    assert f"{CLIENT_SOURCE}/client.py" in committed
    assert f"{CLIENT_SOURCE}/api/default/check_health.py" in committed


def test_setup_leaves_no_uncommitted_changes(project, run):
    run("task", "setup", cwd=project)

    assert run("git", "status", "--porcelain", cwd=project) == ""


def test_client_check_fails_when_specification_changed(project, run):
    run("task", "check:api", cwd=project)
    specification = project / "api/openapi.yaml"
    specification.write_text(specification.read_text().replace("checkHealth", "fetchHealth"))

    result = subprocess.run(["task", "check:api"], cwd=project, capture_output=True, text=True)

    assert result.returncode != 0
    assert "fetch_health.py" in result.stdout
    assert "Commit the regenerated API client" in result.stdout


def test_commit_hooks_skip_generated_client(project, run):
    """Hooks that reformat the client would make it differ from the generator's output."""
    excluded = yaml.safe_load((project / ".pre-commit-config.yaml").read_text())["exclude"]
    committed = run("git", "ls-files", CLIENT_SOURCE, cwd=project).splitlines()

    assert committed
    assert all(re.search(excluded, path) for path in committed)
    assert not re.search(excluded, "apps/cli/src/cli/main.py")
