# profiles/tutor/ui.py
from __future__ import annotations

from dataclasses import dataclass

from profiles.ui_contract import UIButtons, UITexts


@dataclass(frozen=True)
class TutorUI:
    _texts: UITexts = UITexts(
        titles={
            "main": "📚 Репетитор",
        },
        messages={
            "welcome": "Привет! Давай выберем тему и формат занятий.", "sections_title": "📚 Разделы:"
        },
    )

    _buttons: UIButtons = UIButtons(
        labels={
            "sections": "📚 Разделы",
            "about": "ℹ️ О проекте",
            "help": "❓ Помощь",
            "contacts": "📞 Контакты",
        },
    )

    @property
    def texts(self) -> UITexts:
        return self._texts

    @property
    def buttons(self) -> UIButtons:
        return self._buttons