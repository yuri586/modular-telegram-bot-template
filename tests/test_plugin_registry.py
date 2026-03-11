# tests/test_plugin_registry.py
from __future__ import annotations

import os

# Минимальные env для импортов settings/config в тестах.
os.environ.setdefault("TOKEN", "123456:TEST")
os.environ.setdefault("ADMIN_IDS", "1")
os.environ.setdefault("DEMO_PROFILE", "photographer")

from aiogram.types import BotCommand, KeyboardButton, ReplyKeyboardMarkup

from common.bot_cmds_list import private_commands
from common.capabilities import Caps
from keyboards.admin_reply import admin_kb
from plugins.registry import (
    load_enabled_plugin_admin_buttons,
    load_enabled_plugin_commands,
    load_enabled_plugin_menu_buttons,
    load_enabled_plugin_routers,
    load_enabled_plugins,
)


def _caps(
    *,
    booking: bool = False,
    groups: bool = False,
    shop: bool = False,
    debug_mw: bool = False,
) -> Caps:
    return Caps(
        booking=booking,
        groups=groups,
        shop=shop,
        debug_mw=debug_mw,
    )


def _command_names(commands: list[BotCommand]) -> list[str]:
    return [cmd.command for cmd in commands]


def _reply_button_texts(kb: ReplyKeyboardMarkup) -> list[str]:
    texts: list[str] = []
    for row in kb.keyboard:
        for btn in row:
            if isinstance(btn, KeyboardButton):
                texts.append(btn.text)
    return texts


def test_load_enabled_plugins_empty():
    c = _caps()

    plugins = load_enabled_plugins(c)

    assert [plugin.name for plugin in plugins] == []


def test_load_enabled_plugins_booking_only():
    c = _caps(booking=True)

    plugins = load_enabled_plugins(c)

    assert [plugin.name for plugin in plugins] == ["booking"]


def test_load_enabled_plugins_booking_and_shop():
    c = _caps(booking=True, shop=True)

    plugins = load_enabled_plugins(c)

    assert [plugin.name for plugin in plugins] == ["booking", "shop"]


def test_load_enabled_plugin_routers_empty():
    c = _caps()

    routers = load_enabled_plugin_routers(c)

    assert routers == []


def test_load_enabled_plugin_routers_booking_enabled():
    c = _caps(booking=True)

    routers = load_enabled_plugin_routers(c)

    assert len(routers) >= 1


def test_load_enabled_plugin_commands_empty():
    c = _caps()

    commands = load_enabled_plugin_commands(c)

    assert commands == []


def test_load_enabled_plugin_commands_booking_enabled():
    c = _caps(booking=True)

    commands = load_enabled_plugin_commands(c)

    assert _command_names(commands) == ["booking", "mybookings", "bookings"]


def test_load_enabled_plugin_admin_buttons_empty():
    c = _caps()

    buttons = load_enabled_plugin_admin_buttons(c)

    assert buttons == []


def test_load_enabled_plugin_admin_buttons_booking_and_shop():
    c = _caps(booking=True, shop=True)

    buttons = load_enabled_plugin_admin_buttons(c)

    assert buttons == ["Услуги", "Слоты", "Записи", "Товары"]


def test_load_enabled_plugin_menu_buttons_empty():
    c = _caps()

    buttons = load_enabled_plugin_menu_buttons(c)

    assert buttons == []


def test_load_enabled_plugin_menu_buttons_booking_enabled():
    c = _caps(booking=True)

    buttons = load_enabled_plugin_menu_buttons(c)

    assert [text for text, _ in buttons] == ["📅 Записаться", "📖 Мои записи"]


def test_private_commands_core_only():
    c = _caps()

    commands = private_commands(c)

    assert _command_names(commands) == ["start", "help", "admin"]


def test_private_commands_core_plus_booking():
    c = _caps(booking=True)

    commands = private_commands(c)

    assert _command_names(commands) == [
        "start",
        "help",
        "admin",
        "booking",
        "mybookings",
        "bookings",
    ]


def test_admin_kb_core_only():
    c = _caps()

    kb = admin_kb(c)

    assert _reply_button_texts(kb) == ["Контент", "Баннеры"]


def test_admin_kb_core_plus_booking_and_shop():
    c = _caps(booking=True, shop=True)

    kb = admin_kb(c)

    assert _reply_button_texts(kb) == [
        "Контент",
        "Баннеры",
        "Услуги",
        "Слоты",
        "Записи",
        "Товары",
    ]