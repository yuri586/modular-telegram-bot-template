# profiles/psychologist/ui.py
from __future__ import annotations

from profiles.common_labels import BASE_LABELS, BOOKING_LABELS
from profiles.ui_contract import ProfileUI

ui = ProfileUI(
    labels=BASE_LABELS | BOOKING_LABELS,
    messages={
        "welcome": "Добро пожаловать. Выберите раздел, с которого начнём.",
        "sections_title": "📚 Разделы:",
        "page_not_found": "Страница не найдена",
        "section_missing": "Не выбран раздел.",
        "section_empty": "В разделе «{section_title}» пока нет материалов.",
        "item_or_section_missing": "Нет данных item/section",
        "item_not_found": "Элемент не найден",
    },
    titles={
        "main": "🧠 Психолог",
    },
)