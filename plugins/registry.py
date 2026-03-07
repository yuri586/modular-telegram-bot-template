from __future__ import annotations

from aiogram import Router
from aiogram.types import BotCommand

from common.capabilities import Caps
from plugins.booking.plugin import plugin as booking_plugin
from plugins.contracts import PluginSpec
from plugins.groups.plugin import plugin as groups_plugin
from plugins.shop.plugin import plugin as shop_plugin

PLUGINS: list[PluginSpec] = [
    booking_plugin,
    groups_plugin,
    shop_plugin,
]


def enabled_plugins(caps: Caps) -> list[PluginSpec]:
    return [plugin for plugin in PLUGINS if plugin.is_enabled(caps)]


def load_enabled_plugin_routers(caps: Caps) -> list[Router]:
    routers: list[Router] = []
    for plugin in enabled_plugins(caps):
        routers.extend(plugin.get_routers())
    return routers


def load_enabled_plugin_commands(caps: Caps) -> list[BotCommand]:
    commands: list[BotCommand] = []
    for plugin in enabled_plugins(caps):
        commands.extend(plugin.get_commands())
    return commands


def load_enabled_plugin_admin_buttons(caps: Caps) -> list[str]:
    buttons: list[str] = []
    for plugin in enabled_plugins(caps):
        buttons.extend(plugin.get_admin_buttons())
    return buttons

def load_enabled_plugin_menu_buttons(caps: Caps) -> list[tuple[str, str]]:
    buttons: list[tuple[str, str]] = []
    for plugin in enabled_plugins(caps):
        buttons.extend(plugin.get_menu_buttons())
    return buttons