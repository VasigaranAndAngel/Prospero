"""Desktop/session quirks that only apply to some platforms."""

from __future__ import annotations

import os

from . import IS_LINUX


def configure_qt_platform() -> list[str]:
    """Return Qt arguments for the platform plugin Prospero itself should use.

    Wayland cannot position top-level windows (the spawn slide, dragging and saved
    position all silently do nothing), so on Linux we prefer XWayland when an X display
    is available. This is passed to ``QApplication`` as an argument rather than written
    to ``os.environ``, so applications launched by Prospero keep their own defaults.
    """
    if not IS_LINUX or os.environ.get("QT_QPA_PLATFORM"):
        return []

    wayland_session = os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland" or bool(
        os.environ.get("WAYLAND_DISPLAY")
    )
    if wayland_session and os.environ.get("DISPLAY"):
        return ["-platform", "xcb"]
    return []


__all__ = ["configure_qt_platform"]
