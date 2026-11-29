"""ALX Soft GTK3 themed widgets following DESIGN.md v2.0 sizes and radii."""

from __future__ import annotations

import pathlib
from typing import Callable, Iterable

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GdkPixbuf, Gtk  # noqa: E402

from .theme import apply_theme  # noqa: E402

_ICON_ROOTS = (
    pathlib.Path("/usr/share/icons/ALX-Soft/scalable/apps"),
    pathlib.Path(__file__).resolve().parents[4] / "share" / "icons" / "ALX-Soft" / "scalable" / "apps",
)


def get_app_icon(name: str, size: int = 24) -> Gtk.Image:
    """Resolve an icon from ALX-Soft SVG theme first, then GTK icon theme."""
    for root in _ICON_ROOTS:
        svg = root / f"{name}.svg"
        if svg.is_file():
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(svg), size, size, True)
            return Gtk.Image.new_from_pixbuf(pixbuf)
    img = Gtk.Image.new_from_icon_name(name, Gtk.IconSize.BUTTON)
    img.set_pixel_size(size)
    return img


class AlxWindow(Gtk.Window):
    """Top-level window with optional left traffic-light titlebar (32px, 12px circles)."""

    def __init__(self, title: str, *, width: int = 760, height: int = 520, csd: bool = True) -> None:
        super().__init__(title=title)
        apply_theme()
        self.set_default_size(width, height)
        self.get_style_context().add_class("alx-window")

        self._root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(self._root)

        if csd:
            self.set_decorated(False)
            bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
            bar.get_style_context().add_class("alx-titlebar")

            controls = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
            for cls, cb in (
                ("alx-traffic-close", lambda *_: self.close()),
                ("alx-traffic-minimize", lambda *_: self.iconify()),
                ("alx-traffic-maximize", self._toggle_maximize),
            ):
                btn = Gtk.Button()
                btn.set_size_request(12, 12)
                btn.get_style_context().add_class("alx-traffic")
                btn.get_style_context().add_class(cls)
                btn.connect("clicked", cb)
                controls.pack_start(btn, False, False, 0)

            lbl = Gtk.Label(label=title)
            lbl.get_style_context().add_class("alx-titlebar-title")
            bar.pack_start(controls, False, False, 0)
            bar.set_center_widget(lbl)
            self._root.pack_start(bar, False, False, 0)

        self.content_area = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.content_area.set_margin_top(16)
        self.content_area.set_margin_bottom(16)
        self.content_area.set_margin_start(16)
        self.content_area.set_margin_end(16)
        self._root.pack_start(self.content_area, True, True, 0)

    def _toggle_maximize(self, *_: object) -> None:
        if self.is_maximized():
            self.unmaximize()
        else:
            self.maximize()


class AlxCard(Gtk.Box):
    """Flat tonal card (12px radius, 1px border, 16px padding)."""

    def __init__(self, *, spacing: int = 8) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)
        self.get_style_context().add_class("alx-card")


class AlxSidebar(Gtk.ListBox):
    """200px sidebar navigation list with 32px rows."""

    def __init__(self, items: Iterable[str], on_select: Callable[[str], None] | None = None) -> None:
        super().__init__()
        self.set_size_request(200, -1)
        self.get_style_context().add_class("alx-sidebar")
        self._labels: list[str] = list(items)
        for text in self._labels:
            row = Gtk.ListBoxRow()
            row.get_style_context().add_class("alx-sidebar-row")
            lbl = Gtk.Label(label=text, xalign=0)
            row.add(lbl)
            self.add(row)
        if on_select is not None:
            self.connect("row-selected", lambda _, r: on_select(self._labels[r.get_index()]) if r else None)


class AlxSegmentedControl(Gtk.Box):
    """Segmented mode selector (e.g., Dark / Light)."""

    def __init__(self, options: Iterable[str], active: str, on_change: Callable[[str], None] | None = None) -> None:
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        self.get_style_context().add_class("alx-segmented")
        self._buttons: dict[str, Gtk.Button] = {}
        self._on_change = on_change
        for opt in options:
            btn = Gtk.Button(label=opt)
            btn.connect("clicked", self._handle_click, opt)
            self._buttons[opt] = btn
            self.pack_start(btn, True, True, 0)
        self.set_active(active)

    def set_active(self, value: str) -> None:
        for opt, btn in self._buttons.items():
            ctx = btn.get_style_context()
            if opt == value:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")

    def _handle_click(self, _btn: Gtk.Button, value: str) -> None:
        self.set_active(value)
        if self._on_change is not None:
            self._on_change(value)


class AlxToggleRow(Gtk.Box):
    """44px settings row with label, optional subtitle, and Gtk.Switch."""

    def __init__(self, title: str, *, subtitle: str = "", active: bool = False, on_toggle: Callable[[bool], None] | None = None) -> None:
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.set_size_request(-1, 44)
        self.get_style_context().add_class("alx-list-row")
        text_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        text_box.pack_start(Gtk.Label(label=title, xalign=0), False, False, 0)
        if subtitle:
            sub = Gtk.Label(label=subtitle, xalign=0)
            text_box.pack_start(sub, False, False, 0)
        self.switch = Gtk.Switch()
        self.switch.set_active(active)
        self.switch.set_valign(Gtk.Align.CENTER)
        if on_toggle is not None:
            self.switch.connect("notify::active", lambda sw, _: on_toggle(sw.get_active()))
        self.pack_start(text_box, True, True, 0)
        self.pack_end(self.switch, False, False, 0)


class AlxStatusChip(Gtk.Label):
    """Semantic status chip (OK / WARN / FAIL, 6px radius, JetBrains Mono)."""

    def __init__(self, status: str) -> None:
        norm = status.strip().upper()
        super().__init__(label=norm)
        ctx = self.get_style_context()
        ctx.add_class("alx-chip")
        if norm == "OK":
            ctx.add_class("alx-chip-ok")
        elif norm == "WARN":
            ctx.add_class("alx-chip-warn")
        else:
            ctx.add_class("alx-chip-fail")


class AlxProgressBar(Gtk.ProgressBar):
    """Thin 6px accent progress bar."""

    def __init__(self, fraction: float = 0.0) -> None:
        super().__init__()
        self.set_fraction(max(0.0, min(1.0, fraction)))


class AlxListRow(Gtk.Box):
    """36px list row with left label and optional right widget."""

    def __init__(self, title: str, *, right_widget: Gtk.Widget | None = None) -> None:
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.set_size_request(-1, 36)
        self.get_style_context().add_class("alx-list-row")
        self.pack_start(Gtk.Label(label=title, xalign=0), True, True, 0)
        if right_widget is not None:
            self.pack_end(right_widget, False, False, 0)


class AlxErrorBanner(AlxCard):
    """Readable error surface with expandable technical details (no silent failures)."""

    def __init__(self, message: str, details: str = "") -> None:
        super().__init__(spacing=6)
        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        hdr.pack_start(AlxStatusChip("FAIL"), False, False, 0)
        hdr.pack_start(Gtk.Label(label=message, xalign=0), True, True, 0)
        self.pack_start(hdr, False, False, 0)
        if details:
            exp = Gtk.Expander(label="Details")
            lbl = Gtk.Label(label=details, xalign=0)
            lbl.set_selectable(True)
            lbl.get_style_context().add_class("alx-mono")
            exp.add(lbl)
            self.pack_start(exp, False, False, 0)
