"""Tests for the package version.

Author: Angel Martinez-Tenor, 2026.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import ai_circus


def test_version_matches_pyproject() -> None:
    """`ai_circus.__version__` is the version declared in pyproject.toml."""
    pyproject = tomllib.loads((Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8"))
    assert ai_circus.__version__ == pyproject["project"]["version"]
