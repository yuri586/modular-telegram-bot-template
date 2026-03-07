from __future__ import annotations

from aiogram import Router

from common.capabilities import Caps


def is_enabled(caps: Caps) -> bool:
    return caps.groups


def get_routers() -> list[Router]:
    from plugins.groups.handlers_user_group import user_group_router

    return [user_group_router]