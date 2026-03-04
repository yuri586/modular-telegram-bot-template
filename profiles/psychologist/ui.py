# profiles/psychologist/ui.py
from __future__ import annotations

from dataclasses import dataclass

from profiles.ui_contract import UIButtons, UITexts


@dataclass(frozen=True)
class PsychologistUI:
    _texts: UITexts = UITexts(
        titles={
            "main": "🧠 Психолог",
        },
        messages={
            "welcome": "Добро пожаловать. Выбери раздел, с которого начнём.", "sections_title": "📚 Разделы:"
        },
    )

    _buttons: UIButtons = UIButtons(
    labels={
        "sections": "📚 Разделы",
        "about": "ℹ️ О проекте",
        "help": "❓ Помощь",
        "contacts": "📞 Контакты",

        "home": "⬅️ Назад",
        "to_sections": "⬅️ К разделам",
        "back_to_list": "⬅️ К списку",

        "home_main": "🏠 На главную",
        "to_services": "⬅️ К услугам",
        "to_days": "⬅️ К датам",
        "back": "⬅️ Назад",
        "to_my_bookings": "⬅️ К моим записям",
    }
)

    @property
    def texts(self) -> UITexts:
        return self._texts

    @property
    def buttons(self) -> UIButtons:
        return self._buttons