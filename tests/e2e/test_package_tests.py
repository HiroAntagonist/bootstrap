# ABOUTME: End-to-end tests that a generated project's test command covers added packages.
# ABOUTME: Gives packages passing and failing tests and checks the result of 'task test'.

import subprocess

import pytest

from bootstrap.cli import app

PYTHON_TEST = """from {module} import __name__ as name


def test_package_name():
    assert name == "{expected}"
"""

GO_TEST = """package {module}

import "testing"

func TestHello(t *testing.T) {{
	if got := Hello(); got != "Hello from {expected}" {{
		t.Errorf("unexpected greeting: %s", got)
	}}
}}
"""


@pytest.fixture
def ready_project(project, run):
    run("task", "setup", cwd=project)
    return project


def add_package(runner, name, package_type):
    result = runner.invoke(app, ["add", "package", name, "--type", package_type])
    assert result.exit_code == 0, result.stdout


def write_python_test(project, name, expected):
    tests_dir = project / "packages" / name / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_main.py").write_text(PYTHON_TEST.format(module=name, expected=expected))


def write_go_test(project, name, expected):
    (project / "packages/go" / name / f"{name}_test.go").write_text(GO_TEST.format(module=name, expected=expected))


def run_project_tests(project):
    result = subprocess.run(["task", "test"], cwd=project, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def test_passing_package_tests_are_run(runner, ready_project):
    """Packages may use the same test file names as each other."""
    for name in ["first", "second"]:
        add_package(runner, name, "python")
        write_python_test(ready_project, name, expected=name)
        add_package(runner, name, "go")
        write_go_test(ready_project, name, expected=name)

    exit_code, output = run_project_tests(ready_project)

    assert exit_code == 0, output
    for name in ["first", "second"]:
        assert f"packages/{name}/tests/test_main.py" in output
        assert f"ok  \t{name}\t" in output


@pytest.mark.parametrize(
    ("package_type", "write_test", "failure"),
    [("python", write_python_test, "test_package_name"), ("go", write_go_test, "TestHello")],
)
def test_failing_package_test_fails_the_project(runner, ready_project, package_type, write_test, failure):
    add_package(runner, "broken", package_type)
    write_test(ready_project, "broken", expected="something else")

    exit_code, output = run_project_tests(ready_project)

    assert exit_code != 0, output
    assert failure in output
