from __future__ import annotations

from aiogram.types import BotCommand

from common.capabilities import Caps, caps
from plugins.registry import load_enabled_plugin_commands

CORE_PRIVATE_COMMANDS: list[BotCommand] = [
    BotCommand(command="start", description="Старт"),
    BotCommand(command="help", description="Помощь"),
    BotCommand(command="admin", description="Админ-панель"),
]


def _dedupe_commands(commands: list[BotCommand]) -> list[BotCommand]:
    seen: set[str] = set()
    result: list[BotCommand] = []

    for cmd in commands:
        if cmd.command in seen:
            continue
        seen.add(cmd.command)
        result.append(cmd)

    return result


def private_commands(c: Caps | None = None) -> list[BotCommand]:
    c = c or caps()

    cmds = list(CORE_PRIVATE_COMMANDS)
    cmds.extend(load_enabled_plugin_commands(c))
    return _dedupe_commands(cmds)