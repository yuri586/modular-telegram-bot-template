# keyboards/admin_reply.py
from __future__ import annotations

from aiogram.types import ReplyKeyboardMarkup

from common.capabilities import Caps
from common.capabilities import caps as get_caps
from keyboards.reply import get_keyboard


def _sizes_for(n: int) -> tuple[int, ...]:
    """
    Раскладка по 2 кнопки в ряд, последний ряд 1 (если нечетное).
    5 -> (2,2,1), 4 -> (2,2), 2 -> (2,), 1 -> (1,)
    """
    if n <= 0:
        return (1,)
    sizes: list[int] = []
    while n > 2:
        sizes.append(2)
        n -= 2
    sizes.append(n)
    return tuple(sizes)


def admin_kb(c: Caps | None = None)-> ReplyKeyboardMarkup:
    c = c or get_caps()

    btns: list[str] = ["Контент"]  # core (всегда)

    # booking plugin
    if c.booking:
        btns += ["Услуги", "Слоты", "Записи"]

    # shop plugin
    if c.shop:
        btns += ["Товары"]

    return get_keyboard(
        *btns,
        placeholder="Админ: выбери действие",
        sizes=_sizes_for(len(btns)),
    )


def shop_kb(c: Caps | None = None)-> ReplyKeyboardMarkup:
    """
    Эта клава нужна ТОЛЬКО для shop-плагина.
    Если shop выключен, файл обычно никто не импортирует, но пусть будет корректно.
    """
    c = c or get_caps()
    if not c.shop:
        # безопасный минимум (чтобы не было "пустой клавы")
        return get_keyboard(
            "Контент",
            placeholder="Админ: выбери действие",
            sizes=(1,),
        )

    return get_keyboard(
        "Добавить товар",
        "Товары",
        "Оставить отзыв",
        placeholder="Админ: выбери действие",
        sizes=(2, 1),
    )


# обратная совместимость: старые импорты ADMIN_KB/SHOP_KB не ломаем
ADMIN_KB = admin_kb()
SHOP_KB = shop_kb()