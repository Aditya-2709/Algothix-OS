"""Safe subprocess runner, JSON parser, Polkit elevation, and worker thread helper.

Security invariants:
- NEVER invokes a shell; every command is an explicit list[str].
- Privileged actions always invoke pkexec (Polkit); never prompts for sudo passwords.
- Every error surfaces a human-readable message plus a technical details string.
"""

from __future__ import annotations

import json
import subprocess
import threading
from dataclasses import dataclass
from typing import Any, Callable


class AlxError(Exception):
    """Base error with user-facing message and expandable technical details."""

    def __init__(self, message: str, details: str = "", returncode: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details
        self.returncode = returncode


class AlxTimeoutError(AlxError):
    """Raised when a backend command exceeds its timeout."""


class AlxParseError(AlxError):
    """Raised when a backend command emits malformed JSON."""


class AlxAuthError(AlxError):
    """Raised when Polkit (pkexec) authorization is denied or dismissed."""


@dataclass(frozen=True)
class AlxCommandResult:
    argv: list[str]
    returncode: int
    stdout: str
    stderr: str


def run_cmd(
    argv: list[str],
    *,
    timeout: float = 15.0,
    check: bool = True,
    runner: Callable[..., Any] = subprocess.run,
) -> AlxCommandResult:
    """Run a command strictly with an argument list (no shell)."""
    if not isinstance(argv, list) or not argv or not all(isinstance(a, str) for a in argv):
        raise AlxError("Invalid command specification.", details=f"Expected non-empty list[str], got {argv!r}")

    try:
        proc = runner(
            argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise AlxError(
            f"Required tool '{argv[0]}' is not installed.",
            details=str(exc),
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise AlxTimeoutError(
            f"Command '{argv[0]}' timed out after {timeout:.0f}s.",
            details=f"argv={argv!r}\nstdout={getattr(exc, 'stdout', '')}\nstderr={getattr(exc, 'stderr', '')}",
        ) from exc

    res = AlxCommandResult(
        argv=list(argv),
        returncode=proc.returncode,
        stdout=proc.stdout or "",
        stderr=proc.stderr or "",
    )
    if check and res.returncode != 0:
        raise AlxError(
            f"Command '{argv[0]}' failed (exit {res.returncode}).",
            details=(res.stderr.strip() or res.stdout.strip() or f"Exit status {res.returncode}"),
            returncode=res.returncode,
        )
    return res


def run_json(
    argv: list[str],
    *,
    timeout: float = 15.0,
    runner: Callable[..., Any] = subprocess.run,
) -> Any:
    """Run a command and parse its stdout as strict JSON."""
    res = run_cmd(argv, timeout=timeout, check=True, runner=runner)
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError as exc:
        raise AlxParseError(
            f"Command '{argv[0]}' returned invalid JSON.",
            details=f"{exc}\nRaw output:\n{res.stdout[:500]}",
            returncode=res.returncode,
        ) from exc


def run_privileged(
    argv: list[str],
    *,
    timeout: float = 120.0,
    runner: Callable[..., Any] = subprocess.run,
) -> AlxCommandResult:
    """Run a privileged command via Polkit (pkexec) without shell interpolation."""
    if not argv or not all(isinstance(a, str) for a in argv):
        raise AlxError("Invalid privileged command specification.", details=repr(argv))
    full_argv = ["pkexec", *argv]
    res = run_cmd(full_argv, timeout=timeout, check=False, runner=runner)
    if res.returncode in (126, 127):
        raise AlxAuthError(
            "Administrator authorization was canceled or denied.",
            details=res.stderr.strip() or f"pkexec exited with status {res.returncode}",
            returncode=res.returncode,
        )
    if res.returncode != 0:
        raise AlxError(
            f"Privileged action '{argv[0]}' failed (exit {res.returncode}).",
            details=res.stderr.strip() or res.stdout.strip(),
            returncode=res.returncode,
        )
    return res


def run_async(
    fn: Callable[[], Any],
    *,
    on_done: Callable[[Any], None] | None = None,
    on_error: Callable[[Exception], None] | None = None,
) -> threading.Thread:
    """Execute a blocking backend operation in a daemon worker thread."""

    def _worker() -> None:
        try:
            result = fn()
        except Exception as exc:  # noqa: BLE001
            if on_error is not None:
                on_error(exc)
            return
        if on_done is not None:
            on_done(result)

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()
    return thread
