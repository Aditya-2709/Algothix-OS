# Algothix OS (ALX) Lite — Theming Guide (`docs/THEMING.md`)

`theme/tokens.json` is the **single source of truth** for the **ALX Soft v2.0** design system. Never hand-edit generated CSS, rofi, dunst, or wallpaper files.

## 1. Edit Tokens & Regenerate
1. Edit `theme/tokens.json` (colors, typography, spacing, radii, layout metrics).
2. Run the generator:
   ```bash
   python3 theme/generate.py
   ```
3. Verify WCAG AA contrast and offline CSS parsing:
   ```bash
   python3 -m unittest -v tests/unit/test_alx_ui.py
   ```

## 2. Generated Targets
- `packages/alx-ui/usr/share/alx-ui/css/alx-soft-dark.css` & `alx-soft-light.css` (GTK3 apps)
- `packages/alx-ui/usr/share/alx-ui/tokens.json` (runtime token mirror)
- `packages/alx-ui/usr/share/alx-ui/terminal/alx-soft.tmux.conf` & `alx.vim`
- `packages/alx-desktop-awesome/etc/skel/.config/rofi/alx-soft.rasi` (`Super+Space` launcher)
- `packages/alx-desktop-awesome/etc/skel/.config/dunst/dunstrc` (notifications)
- `packages/alx-branding/usr/share/alx/theme/tokens.env` (shell/SDDM variables)
- `packages/alx-branding/usr/share/backgrounds/alx-soft/*.png` (static flat, gradient, and pre-blurred login/lock wallpapers — zero live blur)

## 3. Switching Dark / Light Mode at Runtime
```bash
alx-theme get
alx-theme set dark
alx-theme set light
```
