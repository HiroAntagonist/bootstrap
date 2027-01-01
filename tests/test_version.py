# ABOUTME: Tests for the version command.
# ABOUTME: Checks that it reports the version declared in pyproject.toml.

import tomllib
from pathlib import Path

from bootstrap.cli import app

PYPROJECT = Path(__file__).parents[1] / "pyproject.toml"


def test_version_matches_project(runner):
    version = tomllib.loads(PYPROJECT.read_text())["project"]["version"]

    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert result.output.strip() == f"Bootstrap CLI v{version}"
