# handlers/menu_processing.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from aiogram.types import InlineKeyboardMarkup
from sqlalchemy.ext.asyncio import AsyncSession

from database.orm_query import orm_get_banner
from keyboards.inline import kb_level0


@dataclass(frozen=True)
class MenuContent:
    kind: Literal["text", "photo"]
    text: str
    photo: str | None = None  # file_id/url


async def get_menu_content_level0(
    session: AsyncSession,
    *,
    page: str,
) -> tuple[MenuContent, InlineKeyboardMarkup]:
    """
    Уровень 0: информационные страницы (main/about/help/contacts...)
    Возвращает (контент, клавиатура).
    """
    banner = await orm_get_banner(session, page)
    if not banner:
        # мягкий фолбэк, чтобы бот не падал
        content = MenuContent(kind="text", text="Страница не найдена.")
        return content, kb_level0()

    text = banner.description or ""
    if banner.photo:
        content = MenuContent(kind="photo", text=text, photo=banner.photo)
    else:
        content = MenuContent(kind="text", text=text or "…")

    return content, kb_level0()