"""Tests for alx-ui theme CSS, offline tokens, WCAG AA contrast, SVG icons, fonts, and GTK3 widgets."""

from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import xml.etree.ElementTree as ET

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/alx-ui/usr/lib/python3/dist-packages"))
import alx_ui  # noqa: E402


def _contrast(hex1: str, hex2: str) -> float:
    def _lum(h: str) -> float:
        h = h.lstrip("#")
        rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    l1, l2 = sorted([_lum(hex1), _lum(hex2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


class TestAlxUi(unittest.TestCase):
    def test_css_parses_offline_in_gtk3(self) -> None:
        for mode in ("dark", "light"):
            css_path = alx_ui.get_css_path(mode)
            self.assertTrue(css_path.is_file(), f"Missing CSS: {css_path}")
            raw = css_path.read_text(encoding="utf-8")
            self.assertNotIn("http://", raw)
            self.assertNotIn("https://", raw)
            provider = Gtk.CssProvider()
            provider.load_from_path(str(css_path))

    def test_tokens_wcag_aa_on_accent(self) -> None:
        tokens = alx_ui.load_tokens()
        light = tokens["colors"]["light"]
        dark = tokens["colors"]["dark"]
        self.assertGreaterEqual(_contrast(light["on_accent"], light["accent"]), 4.5)
        self.assertGreaterEqual(_contrast(dark["on_accent"], dark["accent"]), 4.5)

    def test_alx_soft_icons_valid_svg_and_stroke(self) -> None:
        icon_dir = ROOT / "packages/alx-ui/usr/share/icons/ALX-Soft/scalable/apps"
        svgs = sorted(icon_dir.glob("*.svg"))
        self.assertGreaterEqual(len(svgs), 14)
        for svg in svgs:
            txt = svg.read_text(encoding="utf-8")
            ET.fromstring(txt)
            self.assertIn('stroke-width="1.5"', txt, f"Missing 1.5px stroke in {svg.name}")
            self.assertIn('stroke-linecap="round"', txt, f"Missing rounded caps in {svg.name}")

    def test_offline_inter_fonts_bundled(self) -> None:
        fdir = ROOT / "packages/alx-ui/usr/share/fonts/alx-soft"
        self.assertTrue((fdir / "Inter-Regular.otf").is_file())
        self.assertTrue((fdir / "Inter-SemiBold.otf").is_file())

    @unittest.skipUnless(os.environ.get("DISPLAY"), "Requires X11/Xvfb DISPLAY to instantiate Gtk.Window")
    def test_headless_gtk_widgets_under_display(self) -> None:
        win = alx_ui.AlxWindow("ALX Test", width=400, height=300)
        win.content_area.pack_start(alx_ui.AlxCard(), False, False, 0)
        win.content_area.pack_start(alx_ui.AlxSidebar(["General", "Display"]), False, False, 0)
        win.content_area.pack_start(alx_ui.AlxSegmentedControl(["Dark", "Light"], "Dark"), False, False, 0)
        win.content_area.pack_start(alx_ui.AlxToggleRow("Dark Mode", active=True), False, False, 0)
        win.content_area.pack_start(alx_ui.AlxStatusChip("OK"), False, False, 0)
        win.content_area.pack_start(alx_ui.AlxProgressBar(0.5), False, False, 0)
        win.content_area.pack_start(alx_ui.AlxErrorBanner("Sample", "Details"), False, False, 0)
        win.show_all()
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        win.destroy()


if __name__ == "__main__":
    unittest.main()
