"""Tests for the environment given to launched applications."""

from __future__ import annotations

import sys
from unittest.mock import patch

from providers.application_provider._types import Launch


def test_launch_uses_clean_environment(monkeypatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", "/opt/prospero/_internal", raising=False)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setenv("LD_LIBRARY_PATH", "/opt/prospero/_internal:/usr/lib")
    monkeypatch.setenv("QT_PLUGIN_PATH", "/opt/prospero/_internal/PySide6/Qt/plugins")
    monkeypatch.setenv("KEEP_ME", "yes")

    with patch("utils.process.subprocess.Popen") as popen:
        Launch(["/usr/bin/true"])()

    env = popen.call_args.kwargs["env"]
    assert popen.call_args.kwargs["shell"] is False
    assert env["LD_LIBRARY_PATH"] == "/usr/lib"
    assert env["KEEP_ME"] == "yes"
    assert "QT_PLUGIN_PATH" not in env
    assert "QT_QPA_PLATFORM" not in env


def test_launch_shell_command_uses_clean_environment(monkeypatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)

    with patch("utils.process.subprocess.Popen") as popen:
        Launch('start "" /usr/bin/true', shell=True)()

    assert popen.call_args.kwargs["shell"] is True
    assert "QT_QPA_PLATFORM" not in popen.call_args.kwargs["env"]
