# profiles/photographer/ui.py
from __future__ import annotations

from dataclasses import dataclass

from profiles.ui_contract import UIButtons, UITexts


@dataclass(frozen=True)
class PhotographerUI:
    texts: UITexts = UITexts(
        titles={
            "main": "📸 Фотограф",
        },
        messages={
            "welcome": "Добро пожаловать! Выбирай разделы и смотри работы.",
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