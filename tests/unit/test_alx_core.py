"""Unit tests for alx-core (mocked CLIs, errors, timeouts, malformed JSON, Polkit denial, security)."""

from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/alx-core/usr/lib/python3/dist-packages"))

from alx_core import (  # noqa: E402
    AlxAuthError,
    AlxError,
    AlxParseError,
    AlxTimeoutError,
    backends,
    run_async,
    run_cmd,
    run_json,
    run_privileged,
)


def _mock_runner(returncode: int = 0, stdout: str = "", stderr: str = ""):
    def _run(argv, **kwargs):
        assert kwargs.get("shell") is False, "shell=False must always be enforced"
        assert isinstance(argv, list), "argv must be a list"
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    return _run


class TestAlxCore(unittest.TestCase):
    def test_doctor_json_success(self) -> None:
        data = backends.doctor_check(runner=_mock_runner(0, '{"status":"OK","checks":12}'))
        self.assertEqual(data["status"], "OK")
        self.assertEqual(data["checks"], 12)

    def test_malformed_json_raises_parse_error(self) -> None:
        with self.assertRaises(AlxParseError) as ctx:
            run_json(["alx-doctor", "--json"], runner=_mock_runner(0, "{not-valid-json"))
        self.assertIn("invalid JSON", ctx.exception.message)
        self.assertIn("not-valid-json", ctx.exception.details)

    def test_timeout_raises_timeout_error(self) -> None:
        def _timeout(argv, **kwargs):
            raise subprocess.TimeoutExpired(argv, kwargs["timeout"])

        with self.assertRaises(AlxTimeoutError) as ctx:
            run_cmd(["alx-doctor", "--json"], timeout=3.0, runner=_timeout)
        self.assertIn("timed out", ctx.exception.message)

    def test_nonzero_exit_raises_alx_error_with_details(self) -> None:
        with self.assertRaises(AlxError) as ctx:
            run_cmd(["alx-doctor"], runner=_mock_runner(1, "", "zram missing"))
        self.assertEqual(ctx.exception.returncode, 1)
        self.assertIn("zram missing", ctx.exception.details)

    def test_polkit_denied_raises_auth_error(self) -> None:
        for code in (126, 127):
            with self.assertRaises(AlxAuthError) as ctx:
                run_privileged(["/usr/sbin/alx-update"], runner=_mock_runner(code, "", "Dismissed"))
            self.assertEqual(ctx.exception.returncode, code)
            self.assertIn("authorization", ctx.exception.message.lower())

    def test_input_validation_rejects_shell_injection(self) -> None:
        with self.assertRaises(AlxError):
            backends.setup_dry_run("python; rm -rf /")
        with self.assertRaises(AlxError):
            backends.users_add("root && id")
        with self.assertRaises(AlxError):
            backends.theme_set("neon")

    def test_update_status_reads_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            f = pathlib.Path(td) / "updates-available"
            f.write_text("alx-base 2.0\nalx-ui 2.0\n", encoding="utf-8")
            st = backends.update_status(status_file=str(f))
            self.assertEqual(st["available"], 2)
            self.assertTrue(st["present"])

    def test_sysinfo_and_worker_thread(self) -> None:
        done = threading.Event()
        box: dict = {}

        def _on_done(val):
            box["val"] = val
            done.set()

        run_async(backends.sysinfo_snapshot, on_done=_on_done)
        self.assertTrue(done.wait(timeout=5.0))
        self.assertIn("ram_total_mb", box["val"])
        self.assertGreater(box["val"]["ram_total_mb"], 0)

    def test_security_no_shell_true_anywhere_in_alx_core(self) -> None:
        pkg_dir = ROOT / "packages/alx-core/usr/lib/python3/dist-packages/alx_core"
        for py in pkg_dir.glob("*.py"):
            src = py.read_text(encoding="utf-8")
            self.assertNotIn("shell=True", src, f"Forbidden shell=True in {py.name}")


if __name__ == "__main__":
    unittest.main()
