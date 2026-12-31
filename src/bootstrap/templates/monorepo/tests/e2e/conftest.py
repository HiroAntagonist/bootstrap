# ABOUTME: Fixtures for end-to-end tests that run the real backend and CLI.
# ABOUTME: Each test session gets its own backend on a free port.

import subprocess
from collections.abc import Callable, Iterator

import pytest


@pytest.fixture(scope="session")
def backend_url() -> Iterator[str]:
    """Start the backend on a free port, wait for /health, yield its URL, then stop it."""
    raise NotImplementedError


@pytest.fixture
def run_cli() -> Callable[..., subprocess.CompletedProcess[str]]:
    """Return a function that runs the CLI: run_cli("health", api_url=backend_url)."""
    raise NotImplementedError
