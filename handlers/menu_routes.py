from __future__ import annotations

from aiogram.types import InputMediaPhoto
from aiogram import types
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from common.ui import ui_labels
from database.orm_query import orm_get_banner, orm_get_sections
from handlers.menu_engine import route
from keyboards.inline import MenuCB, kb_level0, kb_sections


@route(level=0, page="main")
@route(level=0, page="about")
@route(level=0, page="help")
@route(level=0, page="contacts")
async def _menu_banner(
    call: types.CallbackQuery,
    msg: types.Message,
    data: MenuCB,
    session: AsyncSession,
) -> None:
    labels = ui_labels()
    banner = await orm_get_banner(session, data.page)
    if not banner:
        await call.answer("Страница не найдена", show_alert=True)
        return

    caption = (banner.description or " ").strip() or " "
    caption = caption[:1023]

    if banner.photo:
        if msg.photo:
            media = InputMediaPhoto(media=banner.photo, caption=caption)
            await msg.edit_media(media=media, reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING))
        else:
            try:
                await msg.delete()
            except Exception:
                pass
            await msg.answer_photo(
                photo=banner.photo,
                caption=caption,
                reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
            )
    else:
        if msg.photo:
            await msg.edit_caption(caption=caption, reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING))
        else:
            await msg.edit_text(text=caption, reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING))

    await call.answer()

@route(level=1, page="sections")
async def _menu_sections(call, msg, data, session):
    labels = ui_labels()

    sections = await orm_get_sections(session)

    # текст лучше брать из профиля, но минимально — можно так:
    text = labels.get("sections_title", "📚 Разделы:") if isinstance(labels, dict) else "📚 Разделы:"


    if msg.photo:
        await msg.edit_caption(
            caption=text,
            reply_markup=kb_sections(sections, labels),
        )
    else:
        await msg.edit_text(
            text=text,
            reply_markup=kb_sections(sections, labels),
        )

    await call.answer()