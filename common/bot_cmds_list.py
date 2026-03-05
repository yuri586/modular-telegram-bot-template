# common/bot_cmds_list.py
from __future__ import annotations

from aiogram.types import BotCommand

from common.capabilities import Caps, caps


def private_commands(c: Caps | None = None) -> list[BotCommand]:
    c = c or caps()

    cmds: list[BotCommand] = [
        BotCommand(command="start", description="Старт"),
        BotCommand(command="help", description="Помощь"),
        BotCommand(command="admin", description="Админ-панель"),
    ]

    if c.booking:
        cmds += [
            BotCommand(command="booking", description="Записаться"),
            BotCommand(command="mybookings", description="Мои записи"),
            BotCommand(command="bookings", description="Записи (админ)"),
        ]

    # если появятся команды групп/магазина — добавим сюда так же:
    # if c.groups: ...
    # if c.shop: ...

    return cmds


# backward compat (чтобы старые импорты не падали)
private = private_commands()