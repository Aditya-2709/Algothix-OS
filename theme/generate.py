#!/usr/bin/env python3
"""Generate all ALX Soft theme artifacts from theme/tokens.json (single source of truth).

Outputs:
  - GTK3 CSS (dark & light) -> packages/alx-ui/usr/share/alx-ui/css/
  - Runtime tokens copy     -> packages/alx-ui/usr/share/alx-ui/tokens.json
  - Shell/QML tokens.env    -> packages/alx-branding/usr/share/alx/theme/tokens.env
  - Rofi theme              -> packages/alx-desktop-awesome/etc/skel/.config/rofi/alx-soft.rasi
  - Dunst config            -> packages/alx-desktop-awesome/etc/skel/.config/dunst/dunstrc
  - Terminal/tmux/nvim      -> packages/alx-ui/usr/share/alx-ui/terminal/
  - Static wallpapers & pre-blurred login/lock PNGs (no live blur) -> packages/alx-branding/usr/share/backgrounds/alx-soft/
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "theme" / "tokens.json"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def generate_gtk_css(tokens: dict, mode: str) -> str:
    c = tokens["colors"][mode]
    t = tokens["colors"]["traffic"]
    r = tokens["radii"]
    l = tokens["layout"]
    ui_font = tokens["typography"]["ui_family"]
    mono_font = tokens["typography"]["mono_family"]
    return f"""/* Generated from theme/tokens.json — DO NOT EDIT DIRECTLY (mode: {mode}) */
@define-color alx_desktop {c['desktop']};
@define-color alx_menubar {c['menubar']};
@define-color alx_window {c['window']};
@define-color alx_sidebar {c['sidebar']};
@define-color alx_card {c['card']};
@define-color alx_card_hover {c['card_hover']};
@define-color alx_border {c['border']};
@define-color alx_text {c['text']};
@define-color alx_text_secondary {c['text_secondary']};
@define-color alx_text_faint {c['text_faint']};
@define-color alx_accent {c['accent']};
@define-color alx_accent_hover {c['accent_hover']};
@define-color alx_accent_fill {c['accent_fill']};
@define-color alx_on_accent {c['on_accent']};
@define-color alx_info {c['info']};
@define-color alx_warning {c['warning']};
@define-color alx_danger {c['danger']};

window, .alx-window {{
    background-color: @alx_window;
    color: @alx_text;
    font-family: "{ui_font}", sans-serif;
    font-size: 14px;
}}

.alx-titlebar {{
    min-height: {l['titlebar_height']}px;
    background-color: @alx_menubar;
    border-bottom: 1px solid @alx_border;
    padding: 0 12px;
}}

.alx-titlebar-title {{
    font-weight: 600;
    font-size: 13px;
    color: @alx_text;
}}

button.alx-traffic {{
    min-width: {l['traffic_size']}px;
    min-height: {l['traffic_size']}px;
    padding: 0;
    margin: 0 4px;
    border-radius: 9999px;
    border: none;
    box-shadow: none;
}}
button.alx-traffic-close {{ background-color: {t['close']}; }}
button.alx-traffic-minimize {{ background-color: {t['minimize']}; }}
button.alx-traffic-maximize {{ background-color: {t['maximize']}; }}

.alx-sidebar {{
    min-width: {l['sidebar_width']}px;
    background-color: @alx_sidebar;
    border-right: 1px solid @alx_border;
    padding: 8px;
}}

.alx-sidebar-row {{
    min-height: {l['sidebar_item_height']}px;
    border-radius: {r['control']}px;
    padding: 0 12px;
    color: @alx_text_secondary;
}}
.alx-sidebar-row:selected, .alx-sidebar-row.active {{
    background-color: @alx_accent_fill;
    color: @alx_text;
    font-weight: 600;
}}

.alx-card {{
    background-color: @alx_card;
    border: 1px solid @alx_border;
    border-radius: {r['card']}px;
    padding: 16px;
}}
.alx-card:hover {{
    background-color: @alx_card_hover;
}}

.alx-list-row {{
    min-height: {l['list_row_height']}px;
    padding: 8px 12px;
    border-bottom: 1px solid @alx_border;
}}

button.alx-btn-primary {{
    background-color: @alx_accent;
    color: @alx_on_accent;
    border-radius: {r['control']}px;
    border: none;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 13px;
}}
button.alx-btn-primary:hover {{
    background-color: @alx_accent_hover;
}}

button.alx-btn-secondary {{
    background-color: @alx_card;
    color: @alx_text;
    border: 1px solid @alx_border;
    border-radius: {r['control']}px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 13px;
}}

.alx-segmented {{
    background-color: @alx_sidebar;
    border: 1px solid @alx_border;
    border-radius: {r['control']}px;
    padding: 2px;
}}
.alx-segmented button {{
    background: transparent;
    color: @alx_text_secondary;
    border: none;
    border-radius: {r['chip']}px;
    padding: 4px 12px;
    font-weight: 600;
    font-size: 13px;
}}
.alx-segmented button.active {{
    background-color: @alx_accent;
    color: @alx_on_accent;
}}

.alx-chip {{
    border-radius: {r['chip']}px;
    padding: 2px 8px;
    font-family: "{mono_font}", monospace;
    font-size: 12px;
    font-weight: 600;
}}
.alx-chip-ok {{
    background-color: @alx_accent_fill;
    color: @alx_accent;
}}
.alx-chip-warn {{
    background-color: alpha(@alx_warning, 0.18);
    color: @alx_warning;
}}
.alx-chip-fail {{
    background-color: alpha(@alx_danger, 0.18);
    color: @alx_danger;
}}

.alx-mono {{
    font-family: "{mono_font}", monospace;
    font-size: 13px;
}}

progressbar trough {{
    min-height: 6px;
    border-radius: 9999px;
    background-color: @alx_border;
}}
progressbar progress {{
    min-height: 6px;
    border-radius: 9999px;
    background-color: @alx_accent;
}}

switch {{
    border-radius: 9999px;
    background-color: @alx_border;
}}
*:focus {{
    outline: 2px solid @alx_accent;
    outline-offset: 2px;
}}

switch:checked {{
    background-color: @alx_accent;
}}
"""


def generate_rofi_rasi(tokens: dict) -> str:
    c = tokens["colors"]["dark"]
    r = tokens["radii"]
    return f"""/* Generated from theme/tokens.json — ALX Soft Rofi Launcher (Super+Space) */
configuration {{
    modi: "drun,run,filebrowser";
    show-icons: true;
    icon-theme: "ALX-Soft";
    font: "{tokens['typography']['ui_family']} 13";
    display-drun: "Apps";
    display-run: "Run";
    display-filebrowser: "Files";
}}

* {{
    bg: {c['window']};
    bg-alt: {c['card']};
    fg: {c['text']};
    fg-muted: {c['text_secondary']};
    border-col: {c['border']};
    accent: {c['accent']};
    accent-fill: {c['accent_fill']};
    background-color: transparent;
    text-color: @fg;
}}

window {{
    width: 600px;
    background-color: @bg;
    border: 1px solid;
    border-color: @border-col;
    border-radius: {r['card']}px;
    padding: 16px;
}}

inputbar {{
    background-color: @bg-alt;
    border: 1px solid;
    border-color: @border-col;
    border-radius: {r['control']}px;
    padding: 10px 12px;
    margin: 0 0 12px 0;
    children: [prompt, entry];
}}

prompt {{
    text-color: @accent;
    margin: 0 10px 0 0;
}}

listview {{
    lines: 7;
    columns: 1;
    spacing: 4px;
}}

element {{
    padding: 8px 12px;
    border-radius: {r['control']}px;
}}

element selected {{
    background-color: @accent-fill;
    text-color: @fg;
}}

element-icon {{
    size: 24px;
    margin: 0 10px 0 0;
}}
"""


def generate_dunstrc(tokens: dict) -> str:
    c = tokens["colors"]["dark"]
    r = tokens["radii"]
    return f"""# Generated from theme/tokens.json — ALX Soft Dunst Notifications
[global]
    font = {tokens['typography']['ui_family']} 10
    width = 340
    height = (0, 140)
    origin = top-right
    offset = (16, 40)
    corner_radius = {r['card']}
    frame_width = 1
    frame_color = "{c['border']}"
    separator_color = "{c['border']}"
    padding = 12
    horizontal_padding = 14
    icon_position = left
    max_icon_size = 32
    progress_bar = true
    progress_bar_height = 4
    highlight = "{c['accent']}"

[urgency_low]
    background = "{c['window']}"
    foreground = "{c['text_secondary']}"
    timeout = 4

[urgency_normal]
    background = "{c['window']}"
    foreground = "{c['text']}"
    frame_color = "{c['accent']}"
    timeout = 6

[urgency_critical]
    background = "{c['window']}"
    foreground = "{c['text']}"
    frame_color = "{c['danger']}"
    timeout = 0
"""


def generate_tokens_env(tokens: dict) -> str:
    d = tokens["colors"]["dark"]
    l = tokens["colors"]["light"]
    return f"""# Generated from theme/tokens.json — ALX Soft v{tokens['version']}
ALX_THEME_VERSION="{tokens['version']}"
ALX_DARK_DESKTOP="{d['desktop']}"
ALX_DARK_MENUBAR="{d['menubar']}"
ALX_DARK_WINDOW="{d['window']}"
ALX_DARK_CARD="{d['card']}"
ALX_DARK_BORDER="{d['border']}"
ALX_DARK_TEXT="{d['text']}"
ALX_DARK_MUTED="{d['text_secondary']}"
ALX_DARK_ACCENT="{d['accent']}"
ALX_DARK_ON_ACCENT="{d['on_accent']}"
ALX_LIGHT_DESKTOP="{l['desktop']}"
ALX_LIGHT_MENUBAR="{l['menubar']}"
ALX_LIGHT_WINDOW="{l['window']}"
ALX_LIGHT_CARD="{l['card']}"
ALX_LIGHT_BORDER="{l['border']}"
ALX_LIGHT_TEXT="{l['text']}"
ALX_LIGHT_MUTED="{l['text_secondary']}"
ALX_LIGHT_ACCENT="{l['accent']}"
ALX_LIGHT_ON_ACCENT="{l['on_accent']}"
"""


def generate_terminal_themes(tokens: dict, out_dir: pathlib.Path) -> None:
    d = tokens["colors"]["dark"]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "alx-soft.tmux.conf").write_text(
        f"""# Generated from theme/tokens.json — ALX Soft tmux theme
set -g status-style "bg={d['menubar']},fg={d['text']}"
set -g window-status-current-style "bg={d['accent_fill']},fg={d['accent']},bold"
set -g pane-border-style "fg={d['border']}"
set -g pane-active-border-style "fg={d['accent']}"
set -g message-style "bg={d['card']},fg={d['text']}"
""",
        encoding="utf-8",
    )
    (out_dir / "alx.vim").write_text(
        f"""" Generated from theme/tokens.json — ALX Soft Neovim colorscheme
set background=dark
highlight clear
let g:colors_name = 'alx'
hi Normal      guifg={d['text']} guibg={d['desktop']}
hi Comment     guifg={d['text_faint']} gui=italic
hi String      guifg={d['accent']}
hi Keyword     guifg={d['term_magenta']} gui=bold
hi Function    guifg={d['info']}
hi Type        guifg={d['term_cyan']}
hi WarningMsg  guifg={d['warning']}
hi ErrorMsg    guifg={d['danger']}
hi StatusLine  guifg={d['text']} guibg={d['menubar']}
hi Visual      guibg={d['accent_fill']}
""",
        encoding="utf-8",
    )


def generate_wallpapers(tokens: dict, out_dir: pathlib.Path) -> None:
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:
        print("WARNING: Pillow not available; skipping wallpaper PNG generation.", file=sys.stderr)
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    w, h = 1366, 768

    for mode in ("dark", "light"):
        c = tokens["colors"][mode]
        bg_rgb = hex_to_rgb(c["desktop"])
        end_rgb = hex_to_rgb(c["gradient_end"])
        glyph_rgb = hex_to_rgb(c["ascii_glyph"])
        accent_rgb = hex_to_rgb(c["accent_fill"])

        # 1. Clean flat solid wallpaper with subtle geometric ALX mark
        img = Image.new("RGB", (w, h), bg_rgb)
        draw = ImageDraw.Draw(img)
        cx, cy = w // 2, h // 2 - 20
        # Subtle geometric ALX monogram (no external font required)
        draw.rectangle([cx - 120, cy - 36, cx - 80, cy + 36], outline=glyph_rgb, width=6)
        draw.line([(cx - 40, cy - 36), (cx - 40, cy + 36), (cx + 10, cy + 36)], fill=glyph_rgb, width=6)
        draw.line([(cx + 40, cy - 36), (cx + 100, cy + 36)], fill=accent_rgb, width=7)
        draw.line([(cx + 100, cy - 36), (cx + 40, cy + 36)], fill=accent_rgb, width=7)
        img.save(out_dir / f"alx-soft-{mode}-1366x768.png", optimize=True)

        # 2. Gradient + static pre-blurred wallpaper for Login/Lock (no live blur at runtime!)
        grad = Image.new("RGB", (w, h), bg_rgb)
        px = grad.load()
        for y in range(h):
            t = y / float(h - 1)
            r = int(bg_rgb[0] * (1 - t) + end_rgb[0] * t)
            g = int(bg_rgb[1] * (1 - t) + end_rgb[1] * t)
            b = int(bg_rgb[2] * (1 - t) + end_rgb[2] * t)
            for x in range(w):
                px[x, y] = (r, g, b)
        grad.save(out_dir / f"alx-soft-gradient-{mode}-1366x768.png", optimize=True)
        blurred = grad.filter(ImageFilter.GaussianBlur(radius=18))
        blurred.save(out_dir / f"alx-soft-login-{mode}-1366x768.png", optimize=True)


def main() -> int:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))

    css_dir = ROOT / "packages" / "alx-ui" / "usr" / "share" / "alx-ui" / "css"
    css_dir.mkdir(parents=True, exist_ok=True)
    (css_dir / "alx-soft-dark.css").write_text(generate_gtk_css(tokens, "dark"), encoding="utf-8")
    (css_dir / "alx-soft-light.css").write_text(generate_gtk_css(tokens, "light"), encoding="utf-8")

    ui_share = ROOT / "packages" / "alx-ui" / "usr" / "share" / "alx-ui"
    (ui_share / "tokens.json").write_text(json.dumps(tokens, indent=2) + "\n", encoding="utf-8")

    env_path = ROOT / "packages" / "alx-branding" / "usr" / "share" / "alx" / "theme" / "tokens.env"
    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text(generate_tokens_env(tokens), encoding="utf-8")

    rofi_path = ROOT / "packages" / "alx-desktop-awesome" / "etc" / "skel" / ".config" / "rofi" / "alx-soft.rasi"
    rofi_path.parent.mkdir(parents=True, exist_ok=True)
    rofi_path.write_text(generate_rofi_rasi(tokens), encoding="utf-8")

    dunst_path = ROOT / "packages" / "alx-desktop-awesome" / "etc" / "skel" / ".config" / "dunst" / "dunstrc"
    dunst_path.parent.mkdir(parents=True, exist_ok=True)
    dunst_path.write_text(generate_dunstrc(tokens), encoding="utf-8")

    generate_terminal_themes(tokens, ui_share / "terminal")
    generate_wallpapers(tokens, ROOT / "packages" / "alx-branding" / "usr" / "share" / "backgrounds" / "alx-soft")
    print("OK: Generated all ALX Soft theme artifacts from theme/tokens.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
