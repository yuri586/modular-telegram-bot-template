# profiles/psychologist/ui.py
from __future__ import annotations

from dataclasses import dataclass

from profiles.ui_contract import UIButtons, UITexts


@dataclass(frozen=True)
class PsychologistUI:
    texts: UITexts = UITexts(
        titles={
            "main": "🧠 Психолог",
        },
        messages={
            "welcome": "Добро пожаловать. Выбери раздел, с которого начнём.",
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