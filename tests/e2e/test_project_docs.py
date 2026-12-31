# ABOUTME: End-to-end tests for the documentation in generated projects.
# ABOUTME: Checks that the docs exist, are rendered, and only point to paths that exist.

import re

import pytest

from bootstrap.cli import app

DOCS = [
    "README.md",
    "CLAUDE.md",
    "AGENTS.md",
    "docs/layout.md",
    "docs/VISION.md",
    "docs/ARCHITECTURE.md",
    "docs/adr/README.md",
]


def exists_with_exact_case(root, relative_path):
    """Check a path case-sensitively, even on case-insensitive filesystems."""
    current = root
    for part in relative_path.rstrip("/").split("/"):
        if not current.is_dir() or part not in [entry.name for entry in current.iterdir()]:
            return False
        current = current / part
    return True


def referenced_paths(text):
    """Return paths in Markdown links, and in inline code containing only a path."""
    links = re.findall(r"\]\(([^)#:]+)\)", text)
    inline_code = re.findall(r"`([\w.-]+(?:/[\w.-]*)+|[\w.-]+\.(?:md|yml|toml))`", text)
    return links + inline_code


@pytest.fixture(params=["python", "go"])
def project(request, runner, temp_workspace):
    result = runner.invoke(app, ["init", "my-app", "--backend", request.param])
    assert result.exit_code == 0, result.stdout
    return temp_workspace / "my-app"


@pytest.mark.parametrize("doc", DOCS)
def test_doc_exists_and_is_rendered(project, doc):
    assert exists_with_exact_case(project, doc)
    text = (project / doc).read_text()
    assert "{{" not in text
    assert "{%" not in text


def test_claude_instructions_import_agent_instructions(project):
    assert (project / "CLAUDE.md").read_text() == "@AGENTS.md\n"


@pytest.mark.parametrize("doc", ["README.md", "AGENTS.md", "docs/layout.md"])
def test_docs_only_reference_existing_paths(project, doc):
    text = (project / doc).read_text()
    paths = referenced_paths(text)
    assert paths
    missing = [path for path in paths if not exists_with_exact_case(project, path)]
    assert missing == []
