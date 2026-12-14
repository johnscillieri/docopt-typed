"""Nox sessions for testing and linting docopt-typed"""

import nox
from nox_uv import session

# Use uv as the virtualenv backend via the nox-uv plugin
nox.options.default_venv_backend = "uv"

# Fail if a tool is missing from a session, rather than borrowing the outer environment's copy,
# which would run every session on the same Python.
nox.options.error_on_external_run = True


@session(
    python=["3.11", "3.12", "3.13", "3.14", "3.14t", "3.15", "3.15t"],
    uv_groups=["dev"],
)
def tests(session: nox.Session) -> None:
    """Run test suite with pytest."""
    session.run("pytest", "-q")


@session(python=["3.13"], uv_groups=["dev"])
def lint(session: nox.Session) -> None:
    """Lint the codebase with ruff and type check it with ty."""
    session.run("ruff", "check", ".")
    session.run("ruff", "format", "--check", "noxfile.py", "src", "tests")
    session.run("ty", "check")
