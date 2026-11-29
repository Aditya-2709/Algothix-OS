# CHANGE-004 Visual Comparison Report (`docs/screenshots/COMPARISON-REPORT.md`)

> **Honesty Status:** The offline build sandbox does not include `Xvfb`, `scrot`/`import`, or `qemu-system-x86_64`, so live `1366×768` GTK/SDDM screenshots could not be captured in this sandbox. Run `./tests/qemu/capture-ui-screenshots.sh` in your GitHub Codespace / Docker container (`alx-builder:trixie` with `xvfb` + `imagemagick` or QEMU) to populate `docs/screenshots/*.png`.

## Planned Phase 1 Side-by-Side Comparison Matrix (`1366×768`, Dark & Light)

| Screen | Stitch Reference | Captured Screenshot | Known Intentional Differences (Compositor-OFF & Toolkit Reality) |
|---|---|---|---|
| Login (Dark / Light) | `03_login_dark`, `03_login_light` | `PENDING XVFB/QEMU` | Uses real SDDM `userModel`/`sessionModel`, static pre-blurred PNG (`alx-soft-login-*.png`), flat 1px card border (no CSS `backdrop-filter`). |
| Desktop Shell (Dark / Light) | `04_desktop_dark`, `04_desktop_light` | `PENDING XVFB/QEMU` | `tint2` dock on `alx-profile-low` instead of composited `plank`; real `alx-panel-status` output (`LINK` / `UPD`) instead of fake `84%` / `02:05`. |
| Launcher (`Super+Space`) | `05_launcher` | `PENDING XVFB/QEMU` | Native `rofi` (`alx-soft.rasi`) listing real installed `.desktop` apps instead of mockup placeholders. |
| Notifications | `13_notifications` | `PENDING XVFB/QEMU` | Native `dunst` (`dunstrc`) with 1px `#2C323B` / `#3DDC97` border, no drop shadow when compositor is OFF. |
| `alx-ui` Widget Gallery | Stitch components | `PENDING XVFB/QEMU` | Light-mode `on-accent` uses WCAG AA-passing `#252525` (4.52:1) on `#0F9F6A`; left 12px traffic-light controls use flat circles. |
