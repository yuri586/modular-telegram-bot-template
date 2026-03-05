from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Awaitable, Callable

from keyboards.inline import MenuCB

if TYPE_CHECKING:
    from aiogram import types
    from sqlalchemy.ext.asyncio import AsyncSession

Handler = Callable[["types.CallbackQuery", "types.Message", MenuCB, "AsyncSession"], Awaitable[None]]


@dataclass(frozen=True)
class Key:
    level: int
    page: str
    action: str | None = None


ROUTES: dict[Key, Handler] = {}


def route(level: int, page: str, action: str | None = None):
    def deco(fn: Handler) -> Handler:
        ROUTES[Key(level, page, action)] = fn
        return fn
    return deco


async def dispatch_menu(call: "types.CallbackQuery", msg: "types.Message", data: MenuCB, session: "AsyncSession") -> bool:
    fn = ROUTES.get(Key(data.level, data.page, data.action))
    if not fn:
        return False
    await fn(call, msg, data, session)
    return True