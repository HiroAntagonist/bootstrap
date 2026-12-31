# ABOUTME: End-to-end tests for the health check, from the CLI to the backend.
# ABOUTME: Covers a running backend and an unreachable one.


def test_health_reports_running_backend(backend_url, run_cli):
    """The CLI exits with 0 and shows the backend's status."""
    raise NotImplementedError


def test_health_fails_when_backend_is_unreachable(run_cli):
    """The CLI exits with 1 and explains that it could not connect."""
    raise NotImplementedError
