from __future__ import annotations

from config import settings
from profiles.registry import get_profile
from profiles.ui_contract import ProfileUI

_REQUIRED_LABELS = {
    "sections",
    "about",
    "help",
    "contacts",
    "home",
    "to_sections",
    "back_to_list",
    "home_main",
    "to_services",
    "to_days",
    "back",
    "to_my_bookings",
}


def _ui() -> ProfileUI:
    return get_profile(settings.DEMO_PROFILE).ui


def ui_labels() -> dict[str, str]:
    labels = dict(_ui().labels)

    missing = _REQUIRED_LABELS - labels.keys()
    if missing:
        raise RuntimeError(f"Profile UI labels missing: {sorted(missing)}")

    return labels


def ui_msg(key: str, default: str = "") -> str:
    return _ui().messages.get(key, default)


def ui_title(key: str, default: str = "") -> str:
    return _ui().titles.get(key, default)