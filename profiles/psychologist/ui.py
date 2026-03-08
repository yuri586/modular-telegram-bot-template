# profiles/psychologist/ui.py
from __future__ import annotations

from profiles.ui_contract import ProfileUI

ui = ProfileUI(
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
    },
    messages={
        "welcome": "Добро пожаловать. Выбери раздел, с которого начнём.",
        "sections_title": "📚 Разделы:",
    },
    titles={
        "main": "🧠 Психолог",
    },
)