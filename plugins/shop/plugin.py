from __future__ import annotations

from aiogram import Router

from common.capabilities import Caps
from plugins.shop.handlers_admin_private import admin_router as shop_admin_router


def is_enabled(caps: Caps) -> bool:
    return caps.shop


def get_routers() -> list[Router]:
    return [shop_admin_router]