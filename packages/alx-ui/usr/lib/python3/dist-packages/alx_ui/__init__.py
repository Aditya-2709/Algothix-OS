"""alx_ui — Shared GTK3 widget library and ALX Soft theme loader for Algothix OS (ALX) Lite."""

from .theme import apply_theme, current_theme_mode, get_css_path, load_tokens
from .widgets import (
    AlxCard,
    AlxErrorBanner,
    AlxListRow,
    AlxProgressBar,
    AlxSegmentedControl,
    AlxSidebar,
    AlxStatusChip,
    AlxToggleRow,
    AlxWindow,
    get_app_icon,
)

__version__ = "2.0.0"

__all__ = [
    "AlxCard",
    "AlxErrorBanner",
    "AlxListRow",
    "AlxProgressBar",
    "AlxSegmentedControl",
    "AlxSidebar",
    "AlxStatusChip",
    "AlxToggleRow",
    "AlxWindow",
    "apply_theme",
    "current_theme_mode",
    "get_app_icon",
    "get_css_path",
    "load_tokens",
]
