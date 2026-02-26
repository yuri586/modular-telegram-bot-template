# common/texts_for_db.py
from __future__ import annotations

from aiogram.utils.formatting import Bold, as_list, as_marked_section


# 1) Базовые страницы (уровень 0) — это ядро шаблона
CORE_BANNERS: dict[str, str] = {
    "main": "Добро пожаловать!",
    "about": "О проекте / авторе.",
    "help": "Как пользоваться ботом.",
    "contacts": "Контакты и ссылки.",
}


# 2) Опционально: дополнительные страницы, которые часто нужны
# (можешь не сидить на них сейчас, просто как заготовка)
EXTRA_BANNERS: dict[str, str] = {
    "privacy": "Политика конфиденциальности.",
    "terms": "Условия использования.",
}


# 3) Демо-разделы/категории (уровень 1) — НЕ обязательны
# Для универсального шаблона лучше назвать нейтрально.
DEMO_CATEGORIES: list[str] = [
    "Раздел A",
    "Раздел B",
]


# 4) Если хочешь HTML для страниц — держи отдельный пример
# (в core можно не использовать, но удобно иметь)
DEMO_PAGES_HTML: dict[str, str] = {
    "payment": as_marked_section(
        Bold("Варианты оплаты:"),
        "Карта",
        "Наличные",
        marker="✅ ",
    ).as_html(),
    "shipping": as_list(
        as_marked_section(
            Bold("Варианты доставки:"),
            "Курьер",
            "Самовывоз",
            marker="✅ ",
        ),
        as_marked_section(Bold("Нельзя:"), "Голуби", marker="❌ "),
        sep="\n----------------------\n",
    ).as_html(),
}