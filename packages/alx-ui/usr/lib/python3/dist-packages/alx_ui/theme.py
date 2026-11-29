"""Offline ALX Soft theme and token loader for GTK3."""

from __future__ import annotations

import json
import os
import pathlib
from typing import Any

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

_SYSTEM_SHARE = pathlib.Path("/usr/share/alx-ui")
_LOCAL_SHARE = pathlib.Path(__file__).resolve().parents[4] / "share" / "alx-ui"


def _share_dir() -> pathlib.Path:
    if (_SYSTEM_SHARE / "tokens.json").is_file():
        return _SYSTEM_SHARE
    return _LOCAL_SHARE


def load_tokens() -> dict[str, Any]:
    return json.loads((_share_dir() / "tokens.json").read_text(encoding="utf-8"))


def current_theme_mode() -> str:
    env_mode = os.environ.get("ALX_THEME", "").strip().lower()
    if env_mode in ("dark", "light", "high-contrast"):
        return env_mode
    for candidate in (
        pathlib.Path.home() / ".config" / "alx" / "theme",
        pathlib.Path("/etc/alx/theme"),
    ):
        if candidate.is_file():
            val = candidate.read_text(encoding="utf-8", errors="replace").strip().lower()
            if val in ("dark", "light", "high-contrast"):
                return val
    return "dark"


def get_css_path(mode: str | None = None) -> pathlib.Path:
    resolved = mode if mode in ("dark", "light", "high-contrast") else current_theme_mode()
    return _share_dir() / "css" / f"alx-soft-{resolved}.css"


def apply_theme(mode: str | None = None) -> Gtk.CssProvider:
    css_path = get_css_path(mode)
    provider = Gtk.CssProvider()
    provider.load_from_path(str(css_path))
    screen = Gdk.Screen.get_default()
    if screen is not None:
        Gtk.StyleContext.add_provider_for_screen(
            screen,
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
    return provider
