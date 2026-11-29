"""alx_core — Headless Python backend access layer for Algothix OS (ALX) Lite."""

from ._runner import (
    AlxAuthError,
    AlxCommandResult,
    AlxError,
    AlxParseError,
    AlxTimeoutError,
    run_async,
    run_cmd,
    run_json,
    run_privileged,
)

__version__ = "2.0.0"

__all__ = [
    "AlxAuthError",
    "AlxCommandResult",
    "AlxError",
    "AlxParseError",
    "AlxTimeoutError",
    "run_async",
    "run_cmd",
    "run_json",
    "run_privileged",
]
