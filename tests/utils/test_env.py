"""Tests for the clean environment handed to child processes."""

from __future__ import annotations

import os
import sys

from utils.env import child_environment

_BUNDLE = "/opt/prospero/_internal"


def _reset_launcher_vars(monkeypatch) -> None:
    for key in (
        "QT_QPA_PLATFORM",
        "QT_PLUGIN_PATH",
        "QML2_IMPORT_PATH",
        "LD_LIBRARY_PATH",
        "LD_LIBRARY_PATH_ORIG",
        "DYLD_LIBRARY_PATH",
        "DYLD_LIBRARY_PATH_ORIG",
        "_PYI_ARCHIVE_FILE",
        "PYINSTALLER_RESET_ENVIRONMENT",
    ):
        monkeypatch.delenv(key, raising=False)


def test_source_mode_preserves_session_but_drops_qt_overrides(monkeypatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)
    monkeypatch.delattr(sys, "_MEIPASS", raising=False)
    _reset_launcher_vars(monkeypatch)
    monkeypatch.setenv("QT_QPA_PLATFORM", "xcb")
    monkeypatch.setenv("QT_PLUGIN_PATH", f"{_BUNDLE}/PySide6/Qt/plugins")
    monkeypatch.setenv("QML2_IMPORT_PATH", f"{_BUNDLE}/PySide6/Qt/qml")
    monkeypatch.setenv("LD_LIBRARY_PATH", "/usr/lib")
    monkeypatch.setenv("DISPLAY", ":0")
    monkeypatch.setenv("KEEP_ME", "yes")

    env = child_environment()

    assert env["DISPLAY"] == ":0"
    assert env["KEEP_ME"] == "yes"
    assert env["LD_LIBRARY_PATH"] == "/usr/lib"
    assert "QT_QPA_PLATFORM" not in env
    assert "QT_PLUGIN_PATH" not in env
    assert "QML2_IMPORT_PATH" not in env


def test_frozen_mode_restores_original_library_path(monkeypatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", _BUNDLE, raising=False)
    _reset_launcher_vars(monkeypatch)
    monkeypatch.setenv("LD_LIBRARY_PATH", f"{_BUNDLE}:/usr/lib")
    monkeypatch.setenv("LD_LIBRARY_PATH_ORIG", "/usr/lib")
    monkeypatch.setenv("_PYI_ARCHIVE_FILE", "/opt/prospero/Prospero")
    monkeypatch.setenv("PYINSTALLER_RESET_ENVIRONMENT", "0")
    monkeypatch.setenv("QT_PLUGIN_PATH", f"{_BUNDLE}/PySide6/Qt/plugins")
    monkeypatch.setenv("KEEP_ME", "yes")

    env = child_environment()

    assert env["LD_LIBRARY_PATH"] == "/usr/lib"
    assert env["KEEP_ME"] == "yes"
    assert "LD_LIBRARY_PATH_ORIG" not in env
    assert "QT_PLUGIN_PATH" not in env
    assert not any(key.startswith(("_PYI_", "PYINSTALLER_")) for key in env)


def test_frozen_mode_filters_bundle_without_original(monkeypatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", _BUNDLE, raising=False)
    _reset_launcher_vars(monkeypatch)
    monkeypatch.setenv("LD_LIBRARY_PATH", f"{_BUNDLE}:/usr/lib")

    assert child_environment()["LD_LIBRARY_PATH"] == "/usr/lib"

    monkeypatch.setenv("LD_LIBRARY_PATH", _BUNDLE)
    assert "LD_LIBRARY_PATH" not in child_environment()


def test_frozen_mode_filters_bundle_from_search_paths(monkeypatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", _BUNDLE, raising=False)
    _reset_launcher_vars(monkeypatch)
    monkeypatch.setenv("PATH", f"{_BUNDLE}/bin:/usr/bin:/bin")
    monkeypatch.setenv("DYLD_LIBRARY_PATH", f"{_BUNDLE}:/usr/lib")

    env = child_environment()

    assert env["PATH"] == "/usr/bin:/bin"
    assert env["DYLD_LIBRARY_PATH"] == "/usr/lib"
    assert "DYLD_LIBRARY_PATH_ORIG" not in env


def test_child_environment_does_not_mutate_current_environment(monkeypatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)
    _reset_launcher_vars(monkeypatch)
    monkeypatch.setenv("QT_QPA_PLATFORM", "xcb")

    before = dict(os.environ)
    _ = child_environment()

    assert dict(os.environ) == before
