# profiles/tutor/content.py
from __future__ import annotations

TUTOR_BANNERS: dict[str, dict[str, str | None]] = {
    "main": {
        "description": (
            "Привет! Я преподаватель английского.\n\n"
            "Помогу:\n"
            "• заговорить без страха\n"
            "• подтянуть грамматику и словарь\n"
            "• подготовиться к экзаменам/собеседованию\n\n"
            "Нажми «Записаться» и выбери удобное время.\n"
            "Есть пробный урок."
        ),
        "photo": "https://picsum.photos/seed/tutor-main/1200/800",
    },
    "about": {
        "description": (
            "О преподавателе\n\n"
            "Работаю по системе: цель → план → практика → контроль результата.\n"
            "На уроках много разговорной практики и понятные домашние задания.\n\n"
            "Как мы поймём прогресс:\n"
            "• фиксируем стартовый уровень\n"
            "• ставим цель на 4 недели\n"
            "• каждую неделю отмечаем, что стало легче"
        ),
        "photo": "https://picsum.photos/seed/tutor-about/1200/800",
    },
    "help": {
        "description": (
            "Как проходит обучение\n\n"
            "1) Пробный урок: определяем уровень и цель\n"
            "2) Подбираем материалы и темп\n"
            "3) Уроки 1–2 раза в неделю + короткая практика между ними\n\n"
            "Как записаться:\n"
            "• «Записаться» → услуга → дата → время → подтверждение"
        ),
        "photo": "https://picsum.photos/seed/tutor-help/1200/800",
    },
    "contacts": {
        "description": (
            "Контакты\n\n"
            "Telegram: @english_tutor_demo\n"
            "Email: tutor.demo@example.com\n\n"
            "Формат: онлайн (видео/аудио)\n"
            "Часовой пояс: МСК."
        ),
        "photo": "https://picsum.photos/seed/tutor-contacts/1200/800",
    },
}

TUTOR_SECTIONS: list[dict[str, str | None]] = [
    {
        "title": "Уровни и цели",
        "description": "Для начинающих и продолжающих.",
        "photo": "https://picsum.photos/seed/tutor-section-1/1200/800",
    },
    {
        "title": "Методика занятий",
        "description": "Как строим уроки и домашку.",
        "photo": "https://picsum.photos/seed/tutor-section-2/1200/800",
    },
    {
        "title": "Стоимость",
        "description": "Форматы и пакеты.",
        "photo": "https://picsum.photos/seed/tutor-section-3/1200/800",
    },
    {
        "title": "Отзывы",
        "description": "Что говорят ученики.",
        "photo": "https://picsum.photos/seed/tutor-section-4/1200/800",
    },
]

TUTOR_ITEMS: dict[str, list[dict[str, str | int | None]]] = {
    "Уровни и цели": [
        {
            "title": "Beginner → уверенный старт",
            "body": (
                "Если вы «всё понимаете, но не говорите» или давно не занимались.\n"
                "Собираем базу: простые времена, частые конструкции, произношение.\n\n"
                "Результат за 4 недели: первые разговорные шаблоны + уверенность."
            ),
            "photo": "https://picsum.photos/seed/tutor-item-beginner/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Intermediate → разговор и точность",
            "body": (
                "Упор на разговор: темы, словарь, связная речь.\n"
                "Параллельно закрываем слабые места в грамматике.\n\n"
                "Результат: говорить легче, ошибок меньше."
            ),
            "photo": "https://picsum.photos/seed/tutor-item-intermediate/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Собеседование / работа",
            "body": (
                "Готовим ответы, лексику и структуру рассказа о себе.\n"
                "Репетируем типовые вопросы, отрабатываем уверенную подачу.\n\n"
                "Результат: меньше стресса, больше контроля на интервью."
            ),
            "photo": "https://picsum.photos/seed/tutor-item-job/1200/800",
            "sort_order": 30,
        },
    ],
    "Методика занятий": [
        {
            "title": "Урок = практика",
            "body": (
                "Минимум воды — максимум применения.\n"
                "Каждый урок: тема → примеры → разговорная практика → короткое закрепление."
            ),
            "photo": "https://picsum.photos/seed/tutor-item-practice/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Домашка короткая, но регулярная",
            "body": (
                "10–20 минут в день эффективнее, чем 2 часа раз в неделю.\n"
                "Даю задания, которые реально делаются и дают результат."
            ),
            "photo": "https://picsum.photos/seed/tutor-item-homework/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Контроль прогресса",
            "body": (
                "Раз в 2–4 недели делаем мини-тест/чек по навыкам.\n"
                "Понимаем, что улучшилось и что поправить."
            ),
            "photo": "https://picsum.photos/seed/tutor-item-progress/1200/800",
            "sort_order": 30,
        },
    ],
    "Стоимость": [
        {
            "title": "Пробный урок (30 мин)",
            "body": "Диагностика уровня + цель + план на 4 недели.\nСтоимость: 900 ₽",
            "photo": "https://picsum.photos/seed/tutor-item-trial/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Индивидуальный урок (60 мин)",
            "body": "Разговорная практика + грамматика по запросу.\nСтоимость: 2 200 ₽",
            "photo": "https://picsum.photos/seed/tutor-item-lesson/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Пакет 8 уроков",
            "body": "8 × 60 мин — выгоднее и дисциплинирует.\nСтоимость: 16 000 ₽",
            "photo": "https://picsum.photos/seed/tutor-item-pack8/1200/800",
            "sort_order": 30,
        },
    ],
    "Отзывы": [
        {
            "title": "Алексей",
            "body": "«Наконец-то начал говорить. Стало проще формулировать мысли и не зависать.»",
            "photo": "https://picsum.photos/seed/tutor-item-review-1/1200/800",
            "sort_order": 10,
        },
        {
            "title": "Мария",
            "body": "«Домашка короткая, но рабочая. За месяц реально заметен прогресс.»",
            "photo": "https://picsum.photos/seed/tutor-item-review-2/1200/800",
            "sort_order": 20,
        },
        {
            "title": "Дмитрий",
            "body": "«Готовились к интервью — стало намного спокойнее, ответы структурные.»",
            "photo": "https://picsum.photos/seed/tutor-item-review-3/1200/800",
            "sort_order": 30,
        },
    ],
}

TUTOR_SERVICES: list[dict[str, str | None]] = [
    {
        "title": "Пробный урок (30 мин)",
        "description": "Определим уровень и составим план на 4 недели.",
        "price": "900",
    },
    {
        "title": "Индивидуальный урок (60 мин)",
        "description": "Разговор + грамматика + домашка по уровню.",
        "price": "2200",
    },
    {
        "title": "Подготовка к интервью (60 мин)",
        "description": "Репетиция вопросов + лексика + структура ответов.",
        "price": "2500",
    },
]

TUTOR_SLOT_TIMES: tuple[str, ...] = ("10:00", "12:00", "15:00", "17:00", "19:00")
TUTOR_SLOT_DAYS_AHEAD: int = 14