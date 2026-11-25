"""Environment handling for processes started by Prospero."""

from __future__ import annotations

import os
import sys
from pathlib import Path

_PYI_PREFIXES = ("_PYI_", "PYINSTALLER_")
_LAUNCHER_ENV_KEYS = frozenset(
    {
        # PyInstaller's PySide6 runtime hook points Qt at Prospero's bundled plugins/QML modules.
        "QT_PLUGIN_PATH",
        "QML2_IMPORT_PATH",
        # Prospero sets this for its own window positioning; children must pick their own platform.
        "QT_QPA_PLATFORM",
        "LD_LIBRARY_PATH_ORIG",
        "DYLD_LIBRARY_PATH_ORIG",
    }
)


def _bundle_roots() -> tuple[Path, ...]:
    """Directories belonging to a frozen Prospero installation, if identifiable."""
    roots: list[Path] = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        roots.append(Path(meipass).resolve())
    if getattr(sys, "frozen", False):
        roots.append(Path(sys.executable).resolve().parent)
    return tuple(roots)


def _without_bundle_paths(value: str, roots: tuple[Path, ...]) -> str | None:
    """Drop search-path entries that point inside a Prospero bundle."""
    entries = value.split(os.pathsep)
    if not roots:
        return value or None

    kept: list[str] = []
    for entry in entries:
        if not entry:
            kept.append(entry)
            continue
        try:
            resolved = Path(entry).resolve()
        except OSError:
            kept.append(entry)
            continue
        if any(resolved == root or root in resolved.parents for root in roots):
            continue
        kept.append(entry)
    return os.pathsep.join(kept) or None


def child_environment() -> dict[str, str]:
    """Return the environment a child would get if started by the desktop session.

    Launcher-owned variables are removed in *both* source and frozen runs. Frozen builds inherit
    PyInstaller's library paths, its ``_PYI_*`` bookkeeping and the PySide6 runtime hook's Qt plugin
    paths; Prospero itself sets ``QT_QPA_PLATFORM`` on Wayland sessions. Passing any of those to
    another application can make it load Prospero's bundled Qt libraries, which breaks unrelated
    Qt apps (for example ``kde-open`` fails and ``xdg-open`` then exits 4, and Obsidian aborts in
    Qt's platform plugin initialization).

    Everything else - session, user and desktop variables - is preserved unchanged.
    """
    env = dict(os.environ)
    roots = _bundle_roots()

    for key in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
        original = env.pop(f"{key}_ORIG", None)
        value = original if original else env.get(key)
        if value is None:
            continue
        cleaned = _without_bundle_paths(value, roots)
        if cleaned is None:
            _ = env.pop(key, None)
        else:
            env[key] = cleaned

    if "PATH" in env:
        cleaned = _without_bundle_paths(env["PATH"], roots)
        if cleaned is None:
            _ = env.pop("PATH")
        else:
            env["PATH"] = cleaned

    for key in tuple(env):
        if key in _LAUNCHER_ENV_KEYS or key.startswith(_PYI_PREFIXES):
            del env[key]

    return env


__all__ = ["child_environment"]
