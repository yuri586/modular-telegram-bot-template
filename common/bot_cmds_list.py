# common/bot_cmds_list.py
from __future__ import annotations

from aiogram.types import BotCommand

from common.capabilities import Caps, caps
from plugins.registry import load_enabled_plugin_commands


def private_commands(c: Caps | None = None) -> list[BotCommand]:
    c = c or caps()

    cmds: list[BotCommand] = [
        BotCommand(command="start", description="Старт"),
        BotCommand(command="help", description="Помощь"),
        BotCommand(command="admin", description="Админ-панель"),
    ]

    cmds.extend(load_enabled_plugin_commands(c))
    return cmds


# backward compat
private = private_commands()