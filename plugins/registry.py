from __future__ import annotations

from aiogram import Router

from common.capabilities import Caps
from plugins.booking import plugin as booking_plugin
from plugins.groups import plugin as groups_plugin
from plugins.shop import plugin as shop_plugin

PLUGINS = [
    booking_plugin,
    groups_plugin,
    shop_plugin,
]


def load_enabled_plugin_routers(caps: Caps) -> list[Router]:
    routers: list[Router] = []

    for plugin in PLUGINS:
        if plugin.is_enabled(caps):
            routers.extend(plugin.get_routers())

    return routers