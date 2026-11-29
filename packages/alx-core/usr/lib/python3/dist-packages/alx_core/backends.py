"""ALX Core backend domain modules (doctor, setup, update, link, tune, theme, sysinfo, network, audio, display, power, users)."""

from __future__ import annotations

import pathlib
import re
import shutil
import socket
import subprocess
from typing import Any, Callable

from ._runner import AlxError, run_cmd, run_json, run_privileged

_VALID_PROFILE_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
_VALID_USER_RE = re.compile(r"^[a-z_][a-z0-9_-]{0,31}$")


# 1. doctor
def doctor_check(*, root: str | None = None, runner: Callable[..., Any] = subprocess.run) -> dict[str, Any]:
    argv = ["alx-doctor", "--json"]
    if root:
        argv.extend(["--root", root])
    return run_json(argv, timeout=20.0, runner=runner)


# 2. setup
def setup_list(*, runner: Callable[..., Any] = subprocess.run) -> str:
    return run_cmd(["alx-setup", "list"], timeout=10.0, runner=runner).stdout


def setup_list_json(*, runner: Callable[..., Any] = subprocess.run) -> list[dict[str, Any]]:
    return run_json(["alx-setup", "list", "--json"], timeout=10.0, runner=runner)


def setup_dry_run(profile: str, *, remove: bool = False, runner: Callable[..., Any] = subprocess.run) -> str:
    if not _VALID_PROFILE_RE.match(profile):
        raise AlxError("Invalid profile name.", details=f"Rejected profile: {profile!r}")
    argv = ["alx-setup", profile, "--dry-run"]
    if remove:
        argv.append("--remove")
    return run_cmd(argv, timeout=15.0, runner=runner).stdout


def setup_apply(profile: str, *, remove: bool = False, runner: Callable[..., Any] = subprocess.run) -> str:
    if not _VALID_PROFILE_RE.match(profile):
        raise AlxError("Invalid profile name.", details=f"Rejected profile: {profile!r}")
    argv = ["/usr/bin/alx-setup", profile, "-y"]
    if remove:
        argv.append("--remove")
    return run_privileged(argv, timeout=300.0, runner=runner).stdout


# 3. update
def update_status(*, status_file: str = "/var/lib/alx/updates-available") -> dict[str, Any]:
    p = pathlib.Path(status_file)
    if not p.is_file():
        return {"available": 0, "packages": [], "source": str(p), "present": False}
    lines = [ln.strip() for ln in p.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    return {"available": len(lines), "packages": lines, "source": str(p), "present": True}


def update_apply(*, force: bool = False, runner: Callable[..., Any] = subprocess.run) -> str:
    argv = ["/usr/sbin/alx-update"]
    if force:
        argv.append("--force")
    return run_privileged(argv, timeout=600.0, runner=runner).stdout


# 4. link
def link_status(*, runner: Callable[..., Any] = subprocess.run) -> dict[str, Any]:
    return run_json(["alx-link", "status", "--json"], timeout=10.0, runner=runner)


def link_unpair(peer: str, *, runner: Callable[..., Any] = subprocess.run) -> str:
    if not _VALID_PROFILE_RE.match(peer):
        raise AlxError("Invalid peer name.", details=f"Rejected peer: {peer!r}")
    return run_cmd(["alx-link", "unpair", peer], timeout=20.0, runner=runner).stdout


# 5. tune
def tune_current_profile(*, profile_file: str = "/etc/alx/profile") -> str:
    p = pathlib.Path(profile_file)
    if not p.is_file():
        return "unknown"
    return p.read_text(encoding="utf-8", errors="replace").strip().splitlines()[0]


def tune_set_profile(profile: str, *, runner: Callable[..., Any] = subprocess.run) -> str:
    if profile not in ("alx-profile-low", "alx-profile-mid", "low", "mid"):
        raise AlxError("Unsupported performance profile.", details=f"Got {profile!r}")
    return run_privileged(["/usr/sbin/alx-tune", "--profile", profile], timeout=30.0, runner=runner).stdout


# 6. theme
def theme_get(*, runner: Callable[..., Any] = subprocess.run) -> str:
    return run_cmd(["alx-theme", "get"], timeout=5.0, runner=runner).stdout.strip()


def theme_set(mode: str, *, runner: Callable[..., Any] = subprocess.run) -> str:
    if mode not in ("dark", "light", "high-contrast"):
        raise AlxError("Theme mode must be 'dark' or 'light'.", details=f"Got {mode!r}")
    return run_cmd(["alx-theme", "set", mode], timeout=10.0, runner=runner).stdout.strip()


# 7. sysinfo
def sysinfo_snapshot(*, profile_file: str = "/etc/alx/profile") -> dict[str, Any]:
    mem_total_mb = 0
    mem_avail_mb = 0
    meminfo = pathlib.Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("MemTotal:"):
                mem_total_mb = int(line.split()[1]) // 1024
            elif line.startswith("MemAvailable:"):
                mem_avail_mb = int(line.split()[1]) // 1024
    usage = shutil.disk_usage("/")
    return {
        "hostname": socket.gethostname(),
        "profile": tune_current_profile(profile_file=profile_file),
        "ram_total_mb": mem_total_mb,
        "ram_available_mb": mem_avail_mb,
        "disk_total_gb": round(usage.total / (1024**3), 1),
        "disk_free_gb": round(usage.free / (1024**3), 1),
    }


# 8. network
def network_status(*, runner: Callable[..., Any] = subprocess.run) -> list[dict[str, str]]:
    out = run_cmd(["nmcli", "-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "dev"], timeout=8.0, runner=runner).stdout
    rows: list[dict[str, str]] = []
    for line in out.splitlines():
        parts = line.split(":", 3)
        if len(parts) == 4:
            rows.append({"device": parts[0], "type": parts[1], "state": parts[2], "connection": parts[3]})
    return rows


# 9. audio
def audio_get_volume(*, runner: Callable[..., Any] = subprocess.run) -> dict[str, Any]:
    if shutil.which("wpctl"):
        out = run_cmd(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"], timeout=5.0, runner=runner).stdout.strip()
        return {"backend": "pipewire", "raw": out, "muted": "MUTED" in out}
    out = run_cmd(["amixer", "get", "Master"], timeout=5.0, runner=runner).stdout
    return {"backend": "alsa", "raw": out.strip(), "muted": "[off]" in out}


# 10. display
def display_list(*, runner: Callable[..., Any] = subprocess.run) -> list[str]:
    out = run_cmd(["xrandr", "--query"], timeout=5.0, runner=runner).stdout
    return [ln.strip() for ln in out.splitlines() if " connected" in ln]


# 11. power
def power_action(action: str, *, runner: Callable[..., Any] = subprocess.run) -> None:
    if action not in ("suspend", "reboot", "poweroff"):
        raise AlxError("Unsupported power action.", details=f"Got {action!r}")
    run_cmd(["systemctl", action], timeout=10.0, runner=runner)


# 12. users
def users_add(username: str, *, admin: bool = False, runner: Callable[..., Any] = subprocess.run) -> str:
    if not _VALID_USER_RE.match(username):
        raise AlxError("Invalid Linux username.", details=f"Rejected username: {username!r}")
    argv = ["/usr/sbin/alx-adduser", username]
    if admin:
        argv.append("--admin")
    return run_privileged(argv, timeout=30.0, runner=runner).stdout


def audio_set_volume(percent: int, *, runner: Callable[..., Any] = subprocess.run) -> None:
    pct = max(0, min(100, int(percent)))
    if shutil.which("wpctl"):
        run_cmd(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{pct}%"], timeout=5.0, runner=runner)
    else:
        run_cmd(["amixer", "set", "Master", f"{pct}%"], timeout=5.0, runner=runner)


def brightness_get(*, backlight_root: str = "/sys/class/backlight") -> int | None:
    root = pathlib.Path(backlight_root)
    if not root.is_dir():
        return None
    for dev in sorted(root.iterdir()):
        cur_p = dev / "brightness"
        max_p = dev / "max_brightness"
        if cur_p.is_file() and max_p.is_file():
            cur = int(cur_p.read_text(encoding="utf-8").strip())
            mx = max(1, int(max_p.read_text(encoding="utf-8").strip()))
            return int(round((cur / mx) * 100))
    return None


def brightness_set(percent: int, *, runner: Callable[..., Any] = subprocess.run) -> None:
    pct = max(5, min(100, int(percent)))
    run_cmd(["brightnessctl", "set", f"{pct}%"], timeout=5.0, runner=runner)


def dnd_get(*, runner: Callable[..., Any] = subprocess.run) -> bool:
    out = run_cmd(["dunstctl", "is-paused"], timeout=5.0, runner=runner).stdout.strip().lower()
    return out == "true"


def dnd_set(paused: bool, *, runner: Callable[..., Any] = subprocess.run) -> None:
    run_cmd(["dunstctl", "set-paused", "true" if paused else "false"], timeout=5.0, runner=runner)
