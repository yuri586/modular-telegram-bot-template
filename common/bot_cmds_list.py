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
        cmds.extend(
            [
                BotCommand(command="booking", description="Записаться"),
                BotCommand(command="mybookings", description="Мои записи"),
                BotCommand(command="bookings", description="Записи (админ)"),
            ]
        )

    return cmds


# backward compat
private = private_commands()