# ABOUTME: End-to-end test that a generated project works out of the box.
# ABOUTME: Runs the project's own setup, backend tests, and end-to-end tests.


def test_generated_project_passes_its_own_tests(project, run):
    run("task", "setup", cwd=project)
    run("task", "test", cwd=project)
    run("task", "test:e2e", cwd=project)
