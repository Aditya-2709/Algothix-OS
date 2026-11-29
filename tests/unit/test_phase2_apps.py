"""Unit and static security/offline tests for Phase 2 ALX GTK3 apps."""

from __future__ import annotations

import ast
import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/alx-core/usr/lib/python3/dist-packages"))
sys.path.insert(0, str(ROOT / "packages/alx-ui/usr/lib/python3/dist-packages"))

from alx_core import backends  # noqa: E402

APPS = [
    "alx-doctor-gui",
    "alx-setup-gui",
    "alx-link-gui",
    "alx-updates-gui",
    "alx-welcome-gui",
]

DESKTOP_FILES = [
    "alx-doctor.desktop",
    "alx-setup.desktop",
    "alx-link.desktop",
    "alx-updates.desktop",
    "alx-welcome.desktop",
]

FAKE_DATA_STRINGS = [
    "12 OK",
    "algothix-x230",
    "3 updates available",
    "192.168.1.42",
    "cdn.tailwindcss.com",
    "fonts.googleapis.com",
]


class TestPhase2Apps(unittest.TestCase):
    def test_alx_setup_list_json_real_cli(self) -> None:
        setup_bin = str(ROOT / "packages/alx-setup/usr/bin/alx-setup")
        proc = subprocess.run([setup_bin, "list", "--json"], capture_output=True, text=True, check=True, shell=False)
        items = json.loads(proc.stdout)
        self.assertIsInstance(items, list)
        names = {it["name"] for it in items}
        self.assertIn("python", names)
        self.assertIn("assistant", names)
        self.assertGreaterEqual(len(items), 11)

    def test_alx_core_setup_list_json(self) -> None:
        setup_bin = str(ROOT / "packages/alx-setup/usr/bin/alx-setup")
        items = backends.setup_list_json(
            runner=lambda argv, **kw: subprocess.run([setup_bin, *argv[1:]], **kw)
        )
        self.assertTrue(any(it["name"] == "assistant" and it["optional"] is True for it in items))

    def test_all_five_apps_valid_python_no_shell_true_no_fake_data(self) -> None:
        bin_dir = ROOT / "packages/alx-ui/usr/bin"
        for name in APPS:
            p = bin_dir / name
            self.assertTrue(p.is_file(), f"Missing app: {p}")
            src = p.read_text(encoding="utf-8")
            ast.parse(src, filename=str(p))
            self.assertNotIn("shell=True", src, f"Forbidden shell=True in {name}")
            for fake in FAKE_DATA_STRINGS:
                self.assertNotIn(fake, src, f"Fake data '{fake}' found in {name}")

    def test_desktop_entries_exist_and_reference_real_exec(self) -> None:
        app_dir = ROOT / "packages/alx-ui/usr/share/applications"
        for df in DESKTOP_FILES:
            p = app_dir / df
            self.assertTrue(p.is_file(), f"Missing desktop entry: {df}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn("[Desktop Entry]", txt)
            self.assertIn("Exec=alx-", txt)
            self.assertIn("Icon=alx-", txt)


if __name__ == "__main__":
    unittest.main()
