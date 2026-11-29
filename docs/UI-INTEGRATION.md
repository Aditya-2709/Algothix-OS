# CHANGE-004: Stitch UI Integration Plan (`docs/UI-INTEGRATION.md`)

This document maps every visual mockup in `docs/design/stitch/` (38 screens + `alx_soft_design_system.md` + `design_b7026c.md`) to real, offline, lightweight Algothix OS (ALX) Lite interfaces connected to real `alx-*` backends.

> **Rule:** The HTML files in `docs/design/stitch/` are **visual reference only**. None of their HTML, Tailwind CDN scripts, Google Fonts links, inline placeholder data, or unverified assets ship in ALX Lite.

---

## (a) Complete Stitch-to-OS Mapping Table (All 38 Screens)

| Stitch Folder | Implementation Target | Toolkit / Tech | Real Backend Source | Phase |
|---|---|---|---|---|
| `01_boot` | Plymouth / minimal text splash (ASCII ALX + thin progress bar) | Plymouth script / text splash (token-generated) | systemd boot progress | Phase 5 |
| `02_boot_menu_grub` | GRUB2 theme + live ISO ISOLINUX menu | GRUB theme.txt / ISOLINUX PNG (token-generated) | `update-grub` / `live-build` | Phase 5 |
| `03_login_dark` | SDDM theme `alx-soft` (dark variant, pre-blurred wallpaper) | Qt6 QML (`QT_QUICK_BACKEND=software`) | SDDM (`userModel`, `sessionModel`, `sddm.powerOff/reboot/suspend`) | Phase 1 |
| `03_login_light` | SDDM theme `alx-soft` (light variant, pre-blurred wallpaper) | Qt6 QML (`QT_QUICK_BACKEND=software`) | SDDM + `/etc/alx/theme` (`dark`/`light`) | Phase 1 |
| `04_desktop_dark` | XFCE 26px top panel + dock + `xfwm4` left-controls theme + dark wallpaper | XFCE4 panel (`xfce4-panel`), `tint2` dock, `xfwm4`, Pillow PNG | `alx-link status --json`, `/var/lib/alx/updates-available`, `nm-applet`, `upower`, `volumeicon` | Phase 1 |
| `04_desktop_light` | XFCE 26px top panel + dock + `xfwm4` light theme + light wallpaper | Same as above via `alx-theme light` | Same as above + `alx-theme` | Phase 1 |
| `04_desktop_gradient_wallpaper` | Static dark/light gradient wallpaper asset | Pillow-generated static PNG (from `tokens.json`) | `xfconf-query` / `gears.wallpaper` | Phase 1 |
| `04_desktop_files_open` | Desktop with styled file manager window open | `xfwm4` left traffic-light theme + GTK3 CSS | `pcmanfm` / `thunar` | Phase 1 |
| `05_launcher` | Centered command/app/file launcher (`Super+Space`) | `rofi` (`alx-soft.rasi`, generated from `tokens.json`) | Freedesktop `.desktop`, `$PATH`, `filebrowser` | Phase 1 |
| `06_files_dark` | Styled file manager (dark) with real bookmarks (`ALX-Sync` conditional) | `pcmanfm` / `thunar` + ALX Soft GTK3 CSS + `ALX-Soft` icon theme | Local filesystem + `~/.config/gtk-3.0/bookmarks` (Syncthing check) | Phase 1 / 2 |
| `06_files_light` | Styled file manager (light) | Same via `alx-theme light` | Same | Phase 1 / 2 |
| `07_terminal_tmux_neovim` | Terminal palette, `tmux` status theme, Neovim `alx` colorscheme | `.Xresources` (`urxvt`) / `xfce4-terminal`, `tmux.conf`, `alx.vim` | `theme/generate.py` from `tokens.json` | Phase 1 |
| `08_settings_dark` | **ALX Settings** (dark): Appearance, Display, Network, Users, Power, Performance, Updates, About | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `alx-theme`, `xrandr`, `nmcli`, `alx-adduser`, `upower`/`logind`, `alx-tune`, `alx-update`, `alx-doctor` | Phase 3 |
| `08_settings_light` | **ALX Settings** (light) | Same via `alx-theme light` | Same | Phase 3 |
| `09_control_center` | **ALX Control Center** popup from top menu bar | GTK3 popup (`alx-ui` + `alx-core`) | `nmcli`, `wpctl`/`pactl`/`amixer`, `brightnessctl`/sysfs, `dunstctl`, `alx-theme`, `alx-link` | Phase 3 |
| `10_alx_link` | **ALX Link** GUI app (peers, pairing PIN, send/clip/notify) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `alx-link status --json`, `alx-link pair/unpair/send` | Phase 2 |
| `11_alx_doctor` | **ALX Doctor** GUI app (health checks, OK/WARN/FAIL chips, re-run) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `alx-doctor --json` | Phase 2 |
| `12_alx_setup` | **ALX Setup** GUI app (profiles, `--dry-run`, progress bar, live log) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `alx-setup list --json`, `alx-setup <profile> --dry-run`, `pkexec alx-setup` | Phase 2 |
| `13_notifications` | Desktop notification styling (dark/light, 1px border, accent bar) | `dunst` (`dunstrc` generated from `tokens.json`) | `libnotify` / `notify-send` / D-Bus notifications | Phase 1 |
| `14_lock_screen` | Lock screen with pre-blurred static wallpaper & time/user prompt | `light-locker` / `xfce4-screensaver` / `i3lock` wrapper (verified per session) | PAM / `loginctl lock-session` | Phase 1 |
| `15a_installer_welcome` | Calamares Welcome page | Calamares `branding.desc` + QSS stylesheet | Calamares locale/welcome module | Phase 5 |
| `15b_installer_location` | Calamares Location/Timezone page | Calamares QSS + sidebar step list | Calamares locale module | Phase 5 |
| `15c_installer_keyboard` | Calamares Keyboard page | Calamares QSS | Calamares keyboard module | Phase 5 |
| `15d_installer_disk` | Calamares Disk Partitioning (`ext4`-only, no-AES-NI LUKS warning) | Calamares QSS + `alx-calamares-launch` AES-NI guard | Calamares partition module + `/proc/cpuinfo` (`aes`) | Phase 5 |
| `15e_installer_user` | Calamares User Account page | Calamares QSS | Calamares users module | Phase 5 |
| `15f_installer_install_progress` | Calamares Install Progress + QML slideshow | Calamares QML slideshow + QSS | Calamares unpackfs/packages progress | Phase 5 |
| `15g_installer_finished` | Calamares Finished page | Calamares QSS | Calamares finished module | Phase 5 |
| `16_updates` | **ALX Updates** GUI app (available updates, channel, history, apply) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `alx-update --check --json`, `/var/lib/alx/updates-available`, `pkexec alx-update` | Phase 2 |
| `17_alx_welcome` | **ALX Welcome** first-boot window (real profile, RAM, disk, quick actions) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `alx-doctor --json`, `/etc/alx/profile`, `/proc/meminfo`, `df` | Phase 2 |
| `18a_alx_apps_page_1_dark` | **ALX Apps** fullscreen 6×4 grid (Page 1, dark) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | Cached Freedesktop `.desktop` index + `~/.config/alx/apps-layout.json` | Phase 4 |
| `18b_alx_apps_page_2_dark` | **ALX Apps** fullscreen 6×4 grid (Page 2 + Optional section, dark) | GTK3 + Python 3 (`alx-ui` + `alx-core`) | `.desktop` index + `alx-setup list --json` (Optional apps e.g. ALX Assistant) | Phase 4 |
| `18c_alx_apps_search_active_dark` | **ALX Apps** search-as-you-type ranked view (dark) | GTK3 + Python 3 | In-memory prefix/substring/keyword ranker over `.desktop` index | Phase 4 |
| `18d_alx_apps_folder_open` | **ALX Apps** drag-created folder overlay | GTK3 popover/overlay | `~/.config/alx/apps-layout.json` | Phase 4 |
| `18e_alx_apps_hover_selected_context_menu` | **ALX Apps** keyboard selection + right-click context menu | GTK3 `Gtk.Menu` | Open, Keep in Dock, Show in Files, Uninstall (`pkexec apt-get` for non-essential apt pkgs) | Phase 4 |
| `18f_alx_apps_page_1_light` | **ALX Apps** Page 1 (light) | Same via `alx-theme light` | Same | Phase 4 |
| `18g_alx_apps_search_active_light` | **ALX Apps** Search Active (light) | Same via `alx-theme light` | Same | Phase 4 |
| `18h_alx_apps_compact_1024x768` | **ALX Apps** responsive 5×4 grid at `1024×768` | GTK3 responsive grid (`screen.width <= 1024`) | Same | Phase 4 |
| `18i_dock_states_alx_apps` | Dock first icon (3×3 grid with `#3DDC97` center square, tooltip, active dot) | `tint2` / `plank` launcher + `ALX-Soft` SVG icon | `Super+A` / dock click launches `alx-apps` | Phase 4 |

---

## (b) Design Conflicts & Decisions

| # | Conflict Area | Stitch (`alx_soft_design_system.md`) | Prior `docs/DESIGN.md` (v1.0) | Decision & Evidence |
|---|---|---|---|---|
| 1 | **Light-mode `on-accent` color** against `#0F9F6A` | `#252525` | `#FFFFFF` | **Use `#252525` (Stitch).** Computed exact WCAG 2.1 contrast: `#FFFFFF` on `#0F9F6A` is **3.39:1 (FAIL AA normal text)**; `#252525` on `#0F9F6A` is **4.52:1 (PASS AA ≥ 4.5:1)**. (Dark mode `#06130D` on `#3DDC97` is **10.74:1 PASS AAA**.) |
| 2 | **Dark surface palette** | Desktop `#0B0D10`, Menubar `#16191D`, Window `#1E2126`, Sidebar `#181B20`, Card `#252A31`, Border `#2C323B`, Text `#ECEFF4` | Background `#0B0D10`, Surface `#12161B`, Surface-2 `#1A1F26`, Border `#262C35`, Text `#E6EAF0` | **Adopt ALX Soft v2.0 surface hierarchy in `theme/tokens.json`** (`#0B0D10` desktop, `#16191D` menubar, `#1E2126` window, `#252A31` card) because the wider tonal separation reads much more clearly with the compositor OFF and no drop shadows. |
| 3 | **UI Font family** | **Inter** (weights 400 & 600) + **JetBrains Mono** (400 & 600) | Noto Sans + JetBrains Mono | **Use Inter (400/600) + JetBrains Mono (400/600)** bundled locally offline (`packages/alx-ui/usr/share/fonts/alx-soft/` for Inter OFL-1.1 + Debian `fonts-jetbrains-mono` OFL-1.1). Zero Google Fonts network calls. |
| 4 | **Window controls placement** | Left-side 12px traffic-light circles (`#FF5F57`, `#FEBC2E`, `#28C840`, 8px gap, 12px left margin) | Awesome WM right-side text buttons | **Use left-side 12px circles in `xfwm4` (`ALX-Soft` theme) and `alx_ui.AlxWindow` headerbar** (for CSD/non-xfwm4 fallback). Keeps zero Apple artwork—simple flat circles with 1px border when unfocused. |
| 5 | **Dock implementation (`plank` vs `tint2`)** | Floating centered dock, 8px bottom margin, 44px icons, 16px radius | Awesome WM bottom `wibar` | **Use `tint2` as default dock on `alx-profile-low` (compositor-safe, ~6–10 MB RAM, no compositor required for rounded borders/shape) and allow `plank` optionally on `alx-profile-mid`.** `plank` shows black box artifacts when X11 compositing is disabled; `tint2` renders cleanly with compositor OFF. |
| 6 | **Launcher shortcut** | `05_launcher` specifies `Super+Space` | Awesome WM used `Super+d` (`Super+Space` cycled layout) | **Bind `Super+Space` to `rofi` launcher in XFCE ALX Soft session** (and keep `Super+d` as alias). In Awesome WM session, keep `Super+d` + `Super+Space` documented clearly in `alx-cheatsheet`. |

---

## (c) Fake-Data Inventory (Must NEVER Ship)

Every Stitch HTML mockup contains static placeholder strings and external CDN links that are stripped and replaced by real backend calls:

- **External Network Assets (ALL 38 mockups):** `https://cdn.tailwindcss.com` and `https://fonts.googleapis.com/...` → Replaced by local GTK3 CSS (`alx-soft-dark.css`/`alx-soft-light.css`) and local Inter/JetBrains Mono fonts.
- **Login & Lock (`03_login_*`, `14_lock_screen`):** Fake clock `02:05`, `Sunday, November 29`, avatar `AK`, user `alex`, host `algothix-x230` → Real SDDM `userModel`, `/etc/hostname`, live system clock, PAM lock state.
- **Desktop & Control Center (`04_desktop_*`, `09_control_center`, `13_notifications`):** Fake `84%` battery, `Sun Nov 29 02:05`, static Wi-Fi/volume/ALX Link dots → Real `upower`/`/sys/class/power_supply`, `nmcli`, PipeWire/PulseAudio/ALSA (`wpctl`/`pactl`/`amixer`), `alx-link status --json`, `/var/lib/alx/updates-available` (polled ≥ 5s).
- **ALX Link (`10_alx_link`):** Fake host `algothix-x230`, IP `192.168.1.42:742`, fake peers → Real `alx-link status --json`.
- **ALX Doctor (`11_alx_doctor`):** Fake summary `12 OK · 1 WARN · 0 FAIL` → Real `alx-doctor --json`.
- **ALX Setup (`12_alx_setup`):** Fake `Python 3.12, uv, ruff, pyright` cards → Real `alx-setup list --json` and `alx-setup <profile> --dry-run`.
- **ALX Updates (`16_updates`):** Fake `3 updates available`, `alx-soft 2.0.1` → Real `alx-update --check --json` and `/var/lib/alx/updates-available`.
- **ALX Welcome (`17_alx_welcome`):** Fake hardware/RAM/disk stats → Real `alx-core.sysinfo` (`/etc/alx/profile`, `/proc/meminfo`, `df`).
- **ALX Apps (`18a..18i`):** Static hardcoded app tiles & folder counts → Real cached Freedesktop `.desktop` scanner + `~/.config/alx/apps-layout.json` + `alx-setup` optional entries.

---

## (d) Risks & Mitigations

1. **Compositor OFF rendering (Dell Vostro 1015 / Intel GMA):** Rounded corners and shadows can show black corners if a toolkit assumes ARGB compositing. **Mitigation:** Zero `backdrop-blur`, zero translucent window backgrounds, flat 1px borders (`#2C323B` dark / `#DDE1E7` light), pre-blurred static login/lock PNGs, and `tint2` dock instead of `plank` on `alx-profile-low`.
2. **HDD cold-start latency (Python 3 + GTK3):** Importing PyGObject + GTK3 on a 5400 RPM HDD can take 0.8–1.5 s. **Mitigation:** Keep `alx-core` zero-GUI (pure stdlib Python), avoid heavy third-party Python packages, compile `.pyc` bytecode at `.deb` install time (`dh_python3`), and cache the `.desktop` index for `alx-apps` (Phase 4).
3. **CLI `--json` schema gaps:** Only `alx-doctor` and `alx-link status` currently support `--json`; `alx-setup`, `alx-update`, and `alx-tune` do not yet. **Mitigation:** Add `--json` flags cleanly to `alx-setup list`, `alx-update --check`, and `alx-tune --status` (with unit tests) rather than scraping human text.
4. **Privilege escalation security:** Running GTK apps as root is unsafe on X11. **Mitigation:** All UI processes run strictly as the unprivileged user; privileged calls execute via `pkexec` with dedicated Polkit policy rules (`org.algothix.alx.policy`) and argument-list `subprocess.run(..., shell=False)`.

---

## (e) Plan & Estimates for Phases 2 to 5 (Awaiting Review)

- **Phase 2 — Core ALX GTK3 Apps (~2–3 days):** Implement on-demand apps (`alx-doctor-gui`, `alx-setup-gui`, `alx-link-gui`, `alx-updates-gui`, `alx-welcome-gui`) using `alx-ui` + `alx-core`. Target: `< 45 MB` RSS per app, `< 1.0 s` cold start on HDD, zero resident daemons.
- **Phase 3 — ALX Settings & Control Center (~2–3 days):** Implement `alx-settings` (8 panes) and `alx-control-center` popup wired to `nmcli`, PipeWire/PulseAudio/ALSA, `brightnessctl`/sysfs, `dunstctl`, `alx-theme`, `xrandr`, `upower`/`logind`, `alx-adduser` (polkit), and `alx-tune` (polkit).
- **Phase 4 — ALX Apps Fullscreen Grid & Dock Integration (~2–3 days):** Cached `.desktop` scanner, 6×4 / 5×4 (`1024×768`) paged grid, search-as-you-type ranking, drag folders (`~/.config/alx/apps-layout.json`), right-click menu with polkit uninstall for non-essential apt packages, Optional section from `alx-setup`, and `Super+A` + dock 3×3 green-center icon trigger.
- **Phase 5 — Installer, Boot, Accessibility & Polish (~2 days):** Calamares QSS + QML slideshow + no-AES-NI disk warning, GRUB/ISOLINUX/Plymouth themes generated from `tokens.json`, high-contrast accessibility variant + keyboard focus-ring pass, final QEMU 2 GB / 4 GB measurements, and release packaging.
