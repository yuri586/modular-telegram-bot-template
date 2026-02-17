"""
keyboards/reply.py

Здесь собраны три подхода к Reply-клавиатурам в aiogram 3:

1) "Старый стиль": ReplyKeyboardMarkup руками (простая, явная конструкция)
2) Builder-стиль: ReplyKeyboardBuilder (гибче, можно attach/row/adjust)
3) Функция get_keyboard(): быстрый конструктор для большинства случаев

Идея:
- Для учебы: сохраняем все варианты.
- Для практики: используем get_keyboard() как "default way".
"""

from __future__ import annotations
from typing import cast

from typing import Optional, Sequence

from aiogram.types import (
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    KeyboardButton,
    KeyboardButtonPollType,
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder


# ------------------------------------------------------------
# 0) Удаление клавиатуры
# ------------------------------------------------------------
del_kbd = ReplyKeyboardRemove()


# ------------------------------------------------------------
# 1) Старый стиль: ReplyKeyboardMarkup руками
#    Плюс: максимально прозрачно
#    Минус: много ручной рутины
# ------------------------------------------------------------
start_kb_manual = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Меню"),
            KeyboardButton(text="О магазине"),
        ],
        [
            KeyboardButton(text="Варианты доставки"),
            KeyboardButton(text="Варианты оплаты"),
        ],
    ],
    resize_keyboard=True,
    input_field_placeholder="Выберите пункт меню или введите команду...",
)


test_kb_manual = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="Создать опрос", request_poll=KeyboardButtonPollType()),
        ],
        [
            KeyboardButton(text="Отправить номер ☎️", request_contact=True),
            KeyboardButton(text="Отправить геолокацию 📍", request_location=True),
        ],
    ],
    resize_keyboard=True,
    input_field_placeholder="Выберите пункт меню или введите команду...",
)


# ------------------------------------------------------------
# 2) Builder-стиль: ReplyKeyboardBuilder (ручная сборка)
#    Плюс: удобно раскладывать кнопки (adjust/row/attach)
# ------------------------------------------------------------
start_kb_builder = ReplyKeyboardBuilder()
start_kb_builder.add(
    KeyboardButton(text="Меню"),
    KeyboardButton(text="О магазине"),
    KeyboardButton(text="Варианты доставки"),
    KeyboardButton(text="Варианты оплаты"),
)
start_kb_builder.adjust(2, 2)

# Пример "достройки" поверх уже созданной клавиатуры
start_kb_builder_plus = ReplyKeyboardBuilder()
start_kb_builder_plus.attach(start_kb_builder)
start_kb_builder_plus.row(KeyboardButton(text="Оставить отзыв"))


# ------------------------------------------------------------
# 3) Функция-конструктор: get_keyboard()
#    Плюс: быстро, единообразно, меньше копипасты
#    Минус: нестандартные клавиатуры (опросы, web_app, и т.п.)
#          всё равно иногда надо собирать вручную
# ------------------------------------------------------------
def get_keyboard(
    *btns: str,
    placeholder: Optional[str] = None,
    request_contact: Optional[int] = None,
    request_location: Optional[int] = None,
    sizes: Sequence[int] = (2,),
) -> ReplyKeyboardMarkup:
    """
    Универсальная сборка Reply-клавиатуры.

    request_contact / request_location — это ИНДЕКС кнопки в btns,
    которой нужно включить request_contact=True или request_location=True.

    Важно (типовой баг):
    НЕЛЬЗЯ писать `if request_contact` — потому что индекс 0 -> False.
    Поэтому проверяем через `is not None`.

    Пример:
        kb = get_keyboard(
            "Меню",
            "О магазине",
            "Варианты оплаты",
            "Варианты доставки",
            "Отправить номер телефона",
            placeholder="Что вас интересует?",
            request_contact=4,
            sizes=(2, 2, 1),
        )
    """
    keyboard = ReplyKeyboardBuilder()

    for index, text in enumerate(btns):
        if request_contact is not None and request_contact == index:
            keyboard.add(KeyboardButton(text=text, request_contact=True))
            continue

        if request_location is not None and request_location == index:
            keyboard.add(KeyboardButton(text=text, request_location=True))
            continue

        keyboard.add(KeyboardButton(text=text))

    return cast(
    ReplyKeyboardMarkup,
    keyboard.adjust(*sizes).as_markup(
        resize_keyboard=True,
        input_field_placeholder=placeholder,
    ),
    )


# ------------------------------------------------------------
# 4) Готовые клавиатуры через get_keyboard()
# ------------------------------------------------------------
start_kb = get_keyboard(
    "Меню",
    "О магазине",
    "Варианты доставки",
    "Варианты оплаты",
    placeholder="Выберите пункт меню или введите команду...",
    sizes=(2, 2),
)

start_kb_with_review = get_keyboard(
    "Меню",
    "О магазине",
    "Варианты доставки",
    "Варианты оплаты",
    "Оставить отзыв",
    placeholder="Выберите пункт меню или введите команду...",
    sizes=(2, 2, 1),
)

# Пример контакт/гео через индексы:
contact_geo_kb = get_keyboard(
    "Отправить номер ☎️",
    "Отправить геолокацию 📍",
    placeholder="Что отправим?",
    request_contact=0,
    request_location=1,
    sizes=(1, 1),
)
