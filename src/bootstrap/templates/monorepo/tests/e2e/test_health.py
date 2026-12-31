# ABOUTME: End-to-end tests for the health check, from the CLI to the backend.
# ABOUTME: Covers a running backend, an error response, and an unreachable backend.

UNREACHABLE_URL = "http://127.0.0.1:1"


def test_health_reports_running_backend(backend_url, run_cli):
    """The CLI exits with 0 and shows the backend's status."""
    result = run_cli("health", api_url=backend_url)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Status: ok" in result.stdout


def test_health_fails_when_backend_returns_an_error(backend_url, run_cli):
    """The CLI exits with 1 and shows the status code."""
    result = run_cli("health", api_url=f"{backend_url}/missing")

    assert result.returncode == 1, result.stdout + result.stderr
    assert "Backend returned 404" in result.stdout


def test_health_fails_when_backend_is_unreachable(run_cli):
    """The CLI exits with 1 and explains that it could not connect."""
    result = run_cli("health", api_url=UNREACHABLE_URL)

    assert result.returncode == 1, result.stdout + result.stderr
    assert "Could not connect to backend" in result.stdout
