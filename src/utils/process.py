"""Subprocess wrappers that give every child a clean environment."""

from __future__ import annotations

import subprocess
from typing import Any

from .env import child_environment


def popen(*args: Any, **kwargs: Any) -> subprocess.Popen[Any]:  # pyright: ignore[reportAny, reportExplicitAny]
    """``subprocess.Popen`` with launcher-owned environment variables removed."""
    kwargs.setdefault("env", child_environment())
    return subprocess.Popen(*args, **kwargs)  # pyright: ignore[reportAny]


def run(*args: Any, **kwargs: Any) -> subprocess.CompletedProcess[Any]:  # pyright: ignore[reportAny, reportExplicitAny]
    """``subprocess.run`` with launcher-owned environment variables removed."""
    kwargs.setdefault("env", child_environment())
    return subprocess.run(*args, **kwargs)  # pyright: ignore[reportAny, reportUnknownVariableType]


__all__ = ["popen", "run"]
