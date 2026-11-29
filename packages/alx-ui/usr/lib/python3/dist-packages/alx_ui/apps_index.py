"""Cached Freedesktop .desktop scanner, search ranker, folder layout, and uninstall guard for ALX Apps."""

from __future__ import annotations

import configparser
import json
import locale
import os
import pathlib
import re
import shlex
import subprocess
from typing import Any

ESSENTIAL_PACKAGES = frozenset(
    {
        "alx-base",
        "alx-branding",
        "alx-core",
        "alx-desktop-awesome",
        "alx-doctor",
        "alx-installer-config",
        "alx-setup",
        "alx-tune",
        "alx-ui",
        "alx-update",
        "apt",
        "awesome",
        "bash",
        "coreutils",
        "dpkg",
        "libc6",
        "sddm",
        "systemd",
        "xorg",
    }
)

_FIELD_CODES_RE = re.compile(r"\s+%[fFuUdDnNickvm]\b")


def default_desktop_dirs() -> list[pathlib.Path]:
    return [
        pathlib.Path("/usr/share/applications"),
        pathlib.Path.home() / ".local" / "share" / "applications",
    ]


def _dir_signature(dirs: list[pathlib.Path]) -> str:
    parts: list[str] = []
    for d in dirs:
        if d.is_dir():
            st = d.stat()
            parts.append(f"{d}:{st.st_mtime_ns}")
    return "|".join(parts)


def parse_desktop_file(path: pathlib.Path, *, current_desktop: str = "ALX") -> dict[str, Any] | None:
    cp = configparser.RawConfigParser(interpolation=None)
    try:
        cp.read(path, encoding="utf-8")
    except (OSError, configparser.Error):
        return None
    if not cp.has_section("Desktop Entry"):
        return None
    sec = cp["Desktop Entry"]
    if sec.get("Type", "").strip() != "Application":
        return None
    if sec.get("NoDisplay", "false").strip().lower() == "true":
        return None
    if sec.get("Hidden", "false").strip().lower() == "true":
        return None

    only_show = sec.get("OnlyShowIn", "").strip()
    if only_show:
        allowed = {x.strip().upper() for x in only_show.split(";") if x.strip()}
        if current_desktop.upper() not in allowed and "XFCE" not in allowed:
            return None

    lang = (locale.getlocale()[0] or "").split("_")[0]
    name = sec.get(f"Name[{lang}]") or sec.get("Name", "").strip()
    exec_raw = sec.get("Exec", "").strip()
    if not name or not exec_raw:
        return None

    exec_clean = _FIELD_CODES_RE.sub("", exec_raw).strip()
    return {
        "id": path.name,
        "path": str(path),
        "name": name,
        "comment": sec.get("Comment", "").strip(),
        "icon": sec.get("Icon", "application-x-executable").strip(),
        "exec": exec_clean,
        "categories": [c for c in sec.get("Categories", "").split(";") if c],
        "keywords": [k for k in sec.get("Keywords", "").split(";") if k],
        "terminal": sec.get("Terminal", "false").strip().lower() == "true",
    }


def scan_desktop_apps(
    dirs: list[pathlib.Path] | None = None,
    cache_path: pathlib.Path | None = None,
) -> list[dict[str, Any]]:
    scan_dirs = dirs if dirs is not None else default_desktop_dirs()
    cpath = cache_path if cache_path is not None else (pathlib.Path.home() / ".cache" / "alx" / "apps-index.json")
    sig = _dir_signature(scan_dirs)

    if cpath.is_file():
        try:
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if cached.get("signature") == sig and isinstance(cached.get("apps"), list):
                return cached["apps"]
        except (OSError, json.JSONDecodeError):
            pass

    seen: dict[str, dict[str, Any]] = {}
    for d in scan_dirs:
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.desktop")):
            entry = parse_desktop_file(f)
            if entry is not None:
                seen[entry["id"]] = entry

    apps = sorted(seen.values(), key=lambda a: a["name"].lower())
    try:
        cpath.parent.mkdir(parents=True, exist_ok=True)
        cpath.write_text(json.dumps({"signature": sig, "apps": apps}, indent=2), encoding="utf-8")
    except OSError:
        pass
    return apps


def rank_apps(apps: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    q = query.strip().lower()
    if not q:
        return list(apps)

    scored: list[tuple[int, str, dict[str, Any]]] = []
    for app in apps:
        name = app["name"].lower()
        kw = " ".join(app.get("keywords", []) + app.get("categories", [])).lower()
        comment = app.get("comment", "").lower()
        if name.startswith(q):
            score = 0
        elif any(part.startswith(q) for part in name.split()):
            score = 1
        elif q in name:
            score = 2
        elif q in kw or q in comment:
            score = 3
        else:
            continue
        scored.append((score, name, app))
    scored.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in scored]


def load_layout(path: pathlib.Path | None = None) -> dict[str, Any]:
    lpath = path or (pathlib.Path.home() / ".config" / "alx" / "apps-layout.json")
    if lpath.is_file():
        try:
            data = json.loads(lpath.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, json.JSONDecodeError):
            pass
    return {"folders": {}, "pinned": []}


def save_layout(layout: dict[str, Any], path: pathlib.Path | None = None) -> None:
    lpath = path or (pathlib.Path.home() / ".config" / "alx" / "apps-layout.json")
    lpath.parent.mkdir(parents=True, exist_ok=True)
    lpath.write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")


def can_uninstall_package(pkg_name: str) -> bool:
    clean = pkg_name.strip().lower()
    return bool(clean) and clean not in ESSENTIAL_PACKAGES


def resolve_owning_package(desktop_path: str) -> str | None:
    try:
        proc = subprocess.run(
            ["dpkg", "-S", desktop_path],
            capture_output=True,
            text=True,
            timeout=5.0,
            shell=False,
        )
        if proc.returncode == 0 and ":" in proc.stdout:
            return proc.stdout.split(":", 1)[0].strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def launch_app(app: dict[str, Any]) -> None:
    argv = shlex.split(app["exec"])
    if not argv:
        return
    if app.get("terminal"):
        argv = ["urxvt", "-e", *argv]
    subprocess.Popen(argv, shell=False)
