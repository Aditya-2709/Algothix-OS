"""Unit, security, and accessibility tests for CHANGE-004 Phases 3, 4, and 5."""

from __future__ import annotations

import ast
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/alx-core/usr/lib/python3/dist-packages"))
sys.path.insert(0, str(ROOT / "packages/alx-ui/usr/lib/python3/dist-packages"))

from alx_core import backends  # noqa: E402
from alx_ui import apps_index  # noqa: E402


class TestPhases3To5(unittest.TestCase):
    def test_phase3_backends_brightness_and_dnd(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dev = pathlib.Path(td) / "intel_backlight"
            dev.mkdir()
            (dev / "brightness").write_text("500\n", encoding="utf-8")
            (dev / "max_brightness").write_text("1000\n", encoding="utf-8")
            self.assertEqual(backends.brightness_get(backlight_root=td), 50)

        mock_true = lambda argv, **kw: SimpleNamespace(returncode=0, stdout="true\n", stderr="")
        self.assertTrue(backends.dnd_get(runner=mock_true))

    def test_phase3_and_4_apps_valid_python_no_shell_true(self) -> None:
        for name in ("alx-settings", "alx-control-center", "alx-apps"):
            p = ROOT / "packages/alx-ui/usr/bin" / name
            self.assertTrue(p.is_file(), f"Missing {name}")
            src = p.read_text(encoding="utf-8")
            ast.parse(src, filename=str(p))
            self.assertNotIn("shell=True", src)
            self.assertNotIn("cdn.tailwindcss.com", src)

    def test_phase4_desktop_scanner_cache_ranking_and_uninstall_guard(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            app_dir = pathlib.Path(td) / "apps"
            app_dir.mkdir()
            cache_file = pathlib.Path(td) / "apps-index.json"
            layout_file = pathlib.Path(td) / "apps-layout.json"

            (app_dir / "term.desktop").write_text(
                "[Desktop Entry]\nType=Application\nName=Terminal\nExec=urxvt %u\nIcon=alx-terminal\nKeywords=shell;cli;\n",
                encoding="utf-8",
            )
            (app_dir / "hidden.desktop").write_text(
                "[Desktop Entry]\nType=Application\nName=Hidden\nExec=true\nNoDisplay=true\n",
                encoding="utf-8",
            )
            (app_dir / "calc.desktop").write_text(
                "[Desktop Entry]\nType=Application\nName=Calculator\nExec=galculator\nIcon=galculator\n",
                encoding="utf-8",
            )

            apps = apps_index.scan_desktop_apps([app_dir], cache_file)
            self.assertEqual([a["name"] for a in apps], ["Calculator", "Terminal"])
            self.assertTrue(cache_file.is_file())
            self.assertEqual(apps[1]["exec"], "urxvt")

            ranked = apps_index.rank_apps(apps, "ter")
            self.assertEqual(ranked[0]["name"], "Terminal")

            apps_index.save_layout({"folders": {"Dev": ["term.desktop"]}, "pinned": ["term.desktop"]}, layout_file)
            loaded = apps_index.load_layout(layout_file)
            self.assertEqual(loaded["folders"]["Dev"], ["term.desktop"])

            self.assertFalse(apps_index.can_uninstall_package("alx-base"))
            self.assertFalse(apps_index.can_uninstall_package("systemd"))
            self.assertTrue(apps_index.can_uninstall_package("galculator"))

    def test_phase4_dock_first_icon_is_alx_apps(self) -> None:
        tint = (ROOT / "packages/alx-ui/usr/share/alx-ui/desktop/tint2rc").read_text(encoding="utf-8")
        launchers = [ln for ln in tint.splitlines() if ln.startswith("launcher_item_app")]
        self.assertTrue(launchers and "alx-apps.desktop" in launchers[0])

    def test_phase5_calamares_grub_plymouth_and_high_contrast_css(self) -> None:
        cal_dir = ROOT / "packages/alx-installer-config/etc/calamares/branding/alx-soft"
        for fn in ("branding.desc", "stylesheet.qss", "show.qml"):
            self.assertTrue((cal_dir / fn).is_file(), f"Missing Calamares file: {fn}")

        self.assertTrue((ROOT / "packages/alx-branding/usr/share/grub/themes/alx-soft/theme.txt").is_file())
        self.assertTrue((ROOT / "packages/alx-branding/usr/share/plymouth/themes/alx-soft/alx-soft.plymouth").is_file())

        hc_css = ROOT / "packages/alx-ui/usr/share/alx-ui/css/alx-soft-high-contrast.css"
        self.assertTrue(hc_css.is_file())
        provider = Gtk.CssProvider()
        provider.load_from_path(str(hc_css))


if __name__ == "__main__":
    unittest.main()
