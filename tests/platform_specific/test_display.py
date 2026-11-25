"""Tests for Qt platform arguments passed to Prospero itself."""

from __future__ import annotations

import os

from platform_specific import display
from platform_specific.display import configure_qt_platform


def test_wayland_with_x_display_returns_xcb_args(monkeypatch) -> None:
    monkeypatch.setattr(display, "IS_LINUX", True)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setenv("XDG_SESSION_TYPE", "wayland")
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    monkeypatch.setenv("DISPLAY", ":0")

    before = dict(os.environ)
    assert configure_qt_platform() == ["-platform", "xcb"]
    assert dict(os.environ) == before


def test_wayland_display_detected_without_session_type(monkeypatch) -> None:
    monkeypatch.setattr(display, "IS_LINUX", True)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.delenv("XDG_SESSION_TYPE", raising=False)
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.setenv("DISPLAY", ":0")

    assert configure_qt_platform() == ["-platform", "xcb"]


def test_explicit_qt_platform_is_respected(monkeypatch) -> None:
    monkeypatch.setattr(display, "IS_LINUX", True)
    monkeypatch.setenv("QT_QPA_PLATFORM", "wayland")
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.setenv("DISPLAY", ":0")

    assert configure_qt_platform() == []


def test_no_x_display_returns_no_args(monkeypatch) -> None:
    monkeypatch.setattr(display, "IS_LINUX", True)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.delenv("DISPLAY", raising=False)

    assert configure_qt_platform() == []


def test_non_linux_returns_no_args(monkeypatch) -> None:
    monkeypatch.setattr(display, "IS_LINUX", False)
    monkeypatch.delenv("QT_QPA_PLATFORM", raising=False)
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.setenv("DISPLAY", ":0")

    assert configure_qt_platform() == []
