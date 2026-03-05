# handlers/user_private.py
from __future__ import annotations

import logging
import handlers.menu_routes  # noqa: F401
from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession

from common.tg_msg import cap, safe_text
from common.ui import ui_labels
from config import settings
from database.orm_query import orm_get_or_create_user, orm_get_banner
from filters.chat_types import ChatTypeFilter
from handlers.menu_engine import dispatch_menu
from keyboards.inline import MenuCB, kb_level0

logger = logging.getLogger(__name__)

user_private_router = Router()
user_private_router.message.filter(ChatTypeFilter(chat_types=["private"]))


def _missing_page_hint(page: str) -> str:
    return (
        f"Нет страницы <b>{page}</b> в БД.\n\n"
        "Сделай так:\n"
        "1) <code>alembic upgrade head</code>\n"
        "2) Запусти с демо-контентом:\n"
        "   <code>SEED_DEMO=1 DEMO_PROFILE=&lt;profile&gt; python app.py</code>\n"
    )


@user_private_router.message(CommandStart())
async def start_cmd(message: types.Message, session: AsyncSession) -> None:
    labels = ui_labels()

    from_user = message.from_user
    if not from_user:
        await message.answer("Не удалось определить пользователя.")
        return

    await orm_get_or_create_user(
        session,
        tg_id=from_user.id,
        first_name=from_user.first_name,
        last_name=from_user.last_name,
    )

    banner = await orm_get_banner(session, "main")
    if not banner:
        await message.answer(_missing_page_hint("main"))
        return

    if banner.photo:
        await message.answer_photo(
            photo=banner.photo,
            caption=cap(safe_text(banner.description or "")),
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )
    else:
        await message.answer(
            banner.description or "Добро пожаловать!",
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )


@user_private_router.message(Command("help"))
async def help_cmd(message: types.Message, session: AsyncSession) -> None:
    labels = ui_labels()

    banner = await orm_get_banner(session, "help")
    if not banner:
        await message.answer(_missing_page_hint("help"))
        return

    if banner.photo:
        await message.answer_photo(
            photo=banner.photo,
            caption=cap(safe_text(banner.description or "")),
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )
    else:
        await message.answer(
            safe_text(banner.description or ""),
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )


@user_private_router.callback_query(MenuCB.filter())
async def on_menu_cb(call: types.CallbackQuery, callback_data: MenuCB, session: AsyncSession) -> None:
    msg = call.message
    if not isinstance(msg, types.Message):
        await call.answer()
        return

    try:
        handled = await dispatch_menu(call, msg, callback_data, session)
        if not handled:
            await call.answer("Неизвестное действие", show_alert=False)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            logger.warning("Menu edit failed: %s", e)
        await call.answer()