from __future__ import annotations

from config import settings
from profiles.registry import get_profile

def ui_labels() -> dict[str, str]:
    profile = get_profile(settings.DEMO_PROFILE)
    labels = dict(profile.ui.buttons.labels)

    required = {
        "sections","about","help","contacts",
        "home","to_sections","back_to_list",
        "home_main","to_services","to_days","back","to_my_bookings",
    }
    missing = required - labels.keys()
    if missing:
        raise RuntimeError(f"Profile UI labels missing: {sorted(missing)}")

    return labels