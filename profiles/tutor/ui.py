# profiles/tutor/ui.py
from __future__ import annotations

from profiles.common_labels import BASE_LABELS, BOOKING_LABELS
from profiles.ui_contract import ProfileUI

ui = ProfileUI(
    labels=BASE_LABELS | BOOKING_LABELS,
    messages={
        "welcome": "Привет! Давай выберем тему и формат занятий.",
        "sections_title": "📚 Разделы:",
    },
    titles={
        "main": "📚 Репетитор",
    },
)