# profiles/tutor/ui.py
from __future__ import annotations

from dataclasses import dataclass

from profiles.ui_contract import UIButtons, UITexts


@dataclass(frozen=True)
class TutorUI:
    texts: UITexts = UITexts(
        titles={
            "main": "📚 Репетитор",
        },
        messages={
            "welcome": "Привет! Давай выберем тему и формат занятий.",
        },
    )

    buttons: UIButtons = UIButtons(
        labels={
            "sections": "📚 Разделы",
            "about": "ℹ️ О проекте",
            "help": "❓ Помощь",
            "contacts": "📞 Контакты",
        },
    )