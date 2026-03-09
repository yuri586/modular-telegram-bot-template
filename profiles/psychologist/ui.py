# profiles/psychologist/ui.py
from __future__ import annotations

from profiles.common_labels import BASE_LABELS, BOOKING_LABELS
from profiles.ui_contract import ProfileUI

ui = ProfileUI(
    labels=BASE_LABELS | BOOKING_LABELS,
    messages={
        "welcome": "Добро пожаловать. Выбери раздел, с которого начнём.",
        "sections_title": "📚 Разделы:",
    },
    titles={
        "main": "🧠 Психолог",
    },
)