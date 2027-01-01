# ABOUTME: End-to-end tests for the API client package in generated projects.
# ABOUTME: Checks that the client works with only the dependencies it declares.


def test_cli_runs_without_development_dependencies(project, run):
    run("task", "setup", cwd=project)

    output = run("uv", "run", "--isolated", "--no-dev", "my-app-cli", "hello", cwd=project)

    assert "Hello from my-app CLI" in output
