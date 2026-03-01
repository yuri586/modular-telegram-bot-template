# common/texts_for_db.py
from __future__ import annotations


PHOTOGRAPHER_BANNERS: dict[str, dict[str, str | None]] = {
    "main": {
        "description": (
            "Привет. Я Мичурин Илья, семейный и портретный фотограф в Екатеринбурге.\n\n"
            "Снимаю живые истории: пары, семьи, индивидуальные съемки и мероприятия.\n"
            "Нажми «Записаться», чтобы выбрать услугу и удобное время."
        ),
        "photo": "https://picsum.photos/seed/photo-main/1200/800",
    },
    "about": {
        "description": (
            "О фотографе\n\n"
            "7+ лет коммерческой съемки, более 300 съемок в портфолио.\n"
            "Работаю в естественном и студийном свете, помогаю с позированием и образом.\n\n"
            "Мой подход: спокойно, бережно, без «деревянных» кадров."
        ),
        "photo": "https://picsum.photos/seed/photo-about/1200/800",
    },
    "help": {
        "description": (
            "Как записаться\n\n"
            "1. Нажми «Записаться».\n"
            "2. Выбери услугу.\n"
            "3. Выбери дату и время.\n"
            "4. Подтверди запись.\n\n"
            "Если планы изменились, открой «Мои записи» и отмени нужную."
        ),
        "photo": "https://picsum.photos/seed/photo-help/1200/800",
    },
    "contacts": {
        "description": (
            "Контакты\n\n"
            "Telegram: @marina_photo_demo\n"
            "Instagram: @marina.photo.demo\n"
            "Телефон: +7 (900) 000-00-00\n\n"
            "Локация: Екатеринбург и область."
        ),
        "photo": "https://picsum.photos/seed/photo-contacts/1200/800",
    },
}


# Совместимость с текущим startup-сидом (только description).
CORE_BANNERS: dict[str, str] = {
    name: str(payload.get("description", "") or "")
    for name, payload in PHOTOGRAPHER_BANNERS.items()
}


PHOTOGRAPHER_SECTIONS: list[dict[str, str | None]] = [
    {
        "title": "Портфолио",
        "description": "Примеры съемок: пары, семьи, портреты.",
        "photo": "https://picsum.photos/seed/section-portfolio/1200/800",
    },
    {
        "title": "Пакеты и цены",
        "description": "Форматы съемок и стоимость.",
        "photo": "https://picsum.photos/seed/section-prices/1200/800",
    },
    {
        "title": "Подготовка к съемке",
        "description": "Короткие рекомендации перед встречей.",
        "photo": "https://picsum.photos/seed/section-prep/1200/800",
    },
    {
        "title": "Отзывы клиентов",
        "description": "Что говорят клиенты после съемок.",
        "photo": "https://picsum.photos/seed/section-reviews/1200/800",
    },
]


PHOTOGRAPHER_ITEMS: dict[str, list[dict[str, str | int | None]]] = {
    "Портфолио": [
        {
            "title": "Семейная прогулка в парке",
            "body": (
                "Легкая прогулочная съемка на 60 минут.\n"
                "Подходит для семьи с детьми и домашних историй.\n"
                "Результат: теплые, живые и естественные кадры."
            ),
            "photo": "https://picsum.photos/seed/item-family/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Love Story на закате",
            "body": (
                "Романтическая съемка для пары.\n"
                "Подберем локацию, стиль и ритм под вашу историю.\n"
                "Идеально для годовщины, помолвки или просто «про вас»."
            ),
            "photo": "https://picsum.photos/seed/item-love-story/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Персональный портрет в студии",
            "body": (
                "Студийная съемка с мягким светом и акцентом на характер.\n"
                "Подходит для личного бренда, соцсетей и портфолио."
            ),
            "photo": "https://picsum.photos/seed/item-portrait/1200/800",
            "sort_order": 30,
        },
    ],
    "Пакеты и цены": [
        {
            "title": "Мини",
            "body": (
                "30 минут съемки\n"
                "1 локация\n"
                "15 фото в ретуши\n"
                "Стоимость: 3 500 ₽"
            ),
            "photo": "https://picsum.photos/seed/item-pack-mini/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Стандарт",
            "body": (
                "60 минут съемки\n"
                "1-2 локации\n"
                "35 фото в ретуши\n"
                "Стоимость: 6 000 ₽"
            ),
            "photo": "https://picsum.photos/seed/item-pack-std/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Премиум",
            "body": (
                "120 минут съемки\n"
                "До 3 локаций\n"
                "70 фото в ретуши\n"
                "Стоимость: 10 000 ₽"
            ),
            "photo": "https://picsum.photos/seed/item-pack-pro/1200/800",
            "sort_order": 30,
        },
    ],
    "Подготовка к съемке": [
        {
            "title": "Одежда и стиль",
            "body": (
                "Выбирайте спокойные цвета и фактуры без крупных логотипов.\n"
                "Лучше 2-3 сочетающихся комплекта, чем один случайный."
            ),
            "photo": "https://picsum.photos/seed/item-style/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Макияж и укладка",
            "body": (
                "Макияж лучше сделать чуть выразительнее дневного.\n"
                "Если нужна помощь, подскажу проверенных визажистов."
            ),
            "photo": "https://picsum.photos/seed/item-makeup/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Настрой и тайминг",
            "body": (
                "Приходите за 10-15 минут до начала.\n"
                "Главное на съемке - быть собой, остальное я подскажу."
            ),
            "photo": "https://picsum.photos/seed/item-mood/1200/800",
            "sort_order": 30,
        },
    ],
    "Отзывы клиентов": [
        {
            "title": "Анна и Дима",
            "body": (
                "«Очень комфортно, без напряжения. "
                "Получили кадры, которые реально про нас, а не про позы.»"
            ),
            "photo": "https://picsum.photos/seed/item-review-1/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Семья Ковалевых",
            "body": (
                "«С детьми было легко, фото живые и теплые. "
                "Спасибо за терпение и отличную атмосферу.»"
            ),
            "photo": "https://picsum.photos/seed/item-review-2/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Екатерина",
            "body": (
                "«Делали портретную съемку для личного бренда. "
                "Снимки получились очень стильные и “в точку”.»"
            ),
            "photo": "https://picsum.photos/seed/item-review-3/1200/800",
            "sort_order": 30,
        },
    ],
}


PHOTOGRAPHER_SERVICES: list[dict[str, str | None]] = [
    {
        "title": "Индивидуальная съемка (60 мин)",
        "description": "Персональная портретная съемка в студии или на улице.",
        "price": "5000",
    },
    {
        "title": "Love Story (90 мин)",
        "description": "Съемка для пары в выбранной локации.",
        "price": "7500",
    },
    {
        "title": "Семейная съемка (90 мин)",
        "description": "Теплая семейная история с детьми и близкими.",
        "price": "8000",
    },
    {
        "title": "Репортаж (1 час)",
        "description": "Дни рождения, камерные мероприятия, корпоративы.",
        "price": "6000",
    },
]


PHOTOGRAPHER_SLOT_TIMES: tuple[str, ...] = ("10:00", "12:00", "14:00", "16:00", "18:00")
PHOTOGRAPHER_SLOT_DAYS_AHEAD: int = 14
