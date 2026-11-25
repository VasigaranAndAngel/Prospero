"""Tests for the subprocess wrappers used by every launch site."""

from __future__ import annotations

import sys
from unittest.mock import patch

from utils.process import popen, run


def test_popen_passes_clean_environment(monkeypatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setenv("KEEP_ME", "yes")

    with patch("utils.process.subprocess.Popen") as mocked:
        popen(["/bin/true"])

    env = mocked.call_args.kwargs["env"]
    assert env["KEEP_ME"] == "yes"
    assert "QT_QPA_PLATFORM" not in env


def test_run_passes_clean_environment(monkeypatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setenv("KEEP_ME", "yes")

    with patch("utils.process.subprocess.run") as mocked:
        run(["/bin/true"])

    env = mocked.call_args.kwargs["env"]
    assert env["KEEP_ME"] == "yes"
    assert "QT_QPA_PLATFORM" not in env


def test_explicit_environment_is_not_overridden(monkeypatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)

    with patch("utils.process.subprocess.Popen") as mocked:
        popen(["/bin/true"], env={"CUSTOM": "1"})

    assert mocked.call_args.kwargs["env"] == {"CUSTOM": "1"}
