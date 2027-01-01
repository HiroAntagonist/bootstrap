# ABOUTME: Tests for the environment check, using the real tools on this machine.
# ABOUTME: Covers a working environment, missing tools, and a Docker engine that isn't running.

from bootstrap.cli import app


def test_working_environment_passes(runner):
    """Requires every tool to be installed and the Docker engine to be running."""
    result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 0, result.output
    assert "MISSING" not in result.output
    assert "NOT RUNNING" not in result.output


def test_missing_tools_fail(runner, tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))

    result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 1
    assert "MISSING" in result.output
    assert "NOT RUNNING" not in result.output


def test_stopped_docker_engine_fails(runner, tmp_path, monkeypatch):
    monkeypatch.setenv("DOCKER_HOST", f"unix://{tmp_path}/no-engine.sock")

    result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 1
    assert "NOT RUNNING" in result.output
    assert "MISSING" not in result.output
