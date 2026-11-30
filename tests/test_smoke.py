"""Smoke test: proves the package imports and pytest runs in CI."""

import app


def test_package_has_version() -> None:
    """The app package exposes a version string."""
    assert app.__version__ == "0.1.0"
