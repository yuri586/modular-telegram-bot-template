# handlers/user_private.py
from __future__ import annotations

import logging
import handlers.menu_routes  # noqa: F401  (важно: чтобы декораторы выполнились)
from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InputMediaPhoto
from sqlalchemy.ext.asyncio import AsyncSession
from common.ui import ui_labels, ui_msg
from config import settings

from database.orm_query import (
    orm_get_or_create_user,
    orm_get_sections,
    orm_get_section,
    orm_get_banner,
    orm_get_items_page,
    orm_get_item,
)
from handlers.menu_engine import dispatch_menu
from filters.chat_types import ChatTypeFilter
from keyboards.inline import MenuCB, kb_level0, kb_sections, kb_items_list, get_inline_buttons

logger = logging.getLogger(__name__)


CAPTION_LIMIT = 1024

labels = ui_labels()

def _cap(text: str, limit: int = CAPTION_LIMIT) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"

def _safe_text(text: str) -> str:
    # telegram не любит совсем пустые caption/text
    text = (text or "").strip()
    return text if text else " "

def _missing_page_hint(page: str) -> str:
    # Актуальная подсказка под твой текущий runtime:
    # схема создаётся через alembic, демо заливается через SEED_DEMO
    return (
        f"Нет страницы <b>{page}</b> в БД.\n\n"
        "Сделай так:\n"
        "1) <code>alembic upgrade head</code>\n"
        "2) Запусти с демо-контентом:\n"
        "   <code>SEED_DEMO=1 DEMO_PROFILE=&lt;profile&gt; python app.py</code>\n"
    )

async def _replace_with_photo(msg: types.Message, *, photo: str, caption: str, reply_markup):
    # удаляем старый “экран”
    try:
        await msg.delete()
    except Exception:
        pass

    # создаём новый “экран”
    await msg.answer_photo(photo=photo, caption=caption, reply_markup=reply_markup)

user_private_router = Router()
user_private_router.message.filter(ChatTypeFilter(chat_types=["private"]))


@user_private_router.message(CommandStart())
async def start_cmd(message: types.Message, session: AsyncSession) -> None:
    labels = ui_labels()
    from_user = message.from_user
    if not from_user:
        await message.answer("Не удалось определить пользователя.")
        return
    
    # 1) фиксируем пользователя в БД (универсально для любых ботов)
    await orm_get_or_create_user(
        session,
        tg_id=from_user.id,
        first_name=from_user.first_name,
        last_name=from_user.last_name,
    )

    # 2) показываем main
    banner = await orm_get_banner(session, "main")
    if not banner:
        await message.answer(_missing_page_hint("main"))
        return

    if banner.photo:
        await message.answer_photo(
            photo=banner.photo,
            caption=_cap(_safe_text(banner.description or "")),
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )
    else:
        await message.answer(
            banner.description or "Добро пожаловать!",
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )



@user_private_router.message(Command("help"))
async def help_cmd(message: types.Message, session: AsyncSession):
    labels = ui_labels()
    banner = await orm_get_banner(session, "help")
    if not banner:
        await message.answer(_missing_page_hint("help"))
        return

    if banner.photo:
        await message.answer_photo(
            photo=banner.photo,
            caption=_cap(_safe_text(banner.description or "")),
            reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
        )
    else:
        await message.answer(_safe_text(banner.description or ""), reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING))

@user_private_router.callback_query(MenuCB.filter())
async def on_menu_cb(call: types.CallbackQuery, callback_data: MenuCB, session: AsyncSession):
    labels = ui_labels()
    msg = call.message
    if not isinstance(msg, types.Message):
        await call.answer()
        return
    labels = ui_labels()

    try:
        handled = await dispatch_menu(call, msg, callback_data, session)
        if handled:
            return
                # -------------------------
        # ACTION ROUTER (new)
        # -------------------------
        if callback_data.action == "sections":
            sections = await orm_get_sections(session)
            text = ui_msg("sections_title", "📚 Разделы:")
            labels = ui_labels()

            if msg.photo:
                await msg.edit_caption(caption=text, reply_markup=kb_sections(sections, labels))
            else:
                await msg.edit_text(text=text, reply_markup=kb_sections(sections, labels))

            await call.answer()
            return

        if callback_data.action == "page":
            # page must be one of: main/about/help/contacts
            banner = await orm_get_banner(session, callback_data.page)
            if not banner:
                await call.answer("Страница не найдена", show_alert=True)
                return

            # дальше можешь просто переиспользовать твой текущий LEVEL 0 код
            # (по сути копипаста 1-в-1)
            if banner.photo:
                if msg.photo:
                    media = InputMediaPhoto(media=banner.photo, caption=_cap(_safe_text(banner.description or "")))
                    await msg.edit_media(media=media, reply_markup=kb_level0(ui_labels(), enable_booking=settings.ENABLE_BOOKING))
                else:
                    await _replace_with_photo(
                        msg,
                        photo=banner.photo,
                        caption=_cap(_safe_text(banner.description or "")),
                        reply_markup=kb_level0(ui_labels(), enable_booking=settings.ENABLE_BOOKING),
                    )
            else:
                if msg.photo:
                    await msg.edit_caption(
                        caption=_cap(_safe_text(banner.description or "")),
                        reply_markup=kb_level0(ui_labels(), enable_booking=settings.ENABLE_BOOKING),
                    )
                else:
                    await msg.edit_text(
                        text=_safe_text(banner.description or ""),
                        reply_markup=kb_level0(ui_labels(), enable_booking=settings.ENABLE_BOOKING),
                    )

            await call.answer()
            return
        # -------------------------
        # LEVEL 0: баннеры (main/about/help/contacts)
        # -------------------------
        if callback_data.level == 0:
            
            banner = await orm_get_banner(session, callback_data.page)
            if not banner:
                await call.answer("Страница не найдена", show_alert=True)
                return

            if banner.photo:
                if msg.photo:
                    media = InputMediaPhoto(media=banner.photo, caption=_cap(_safe_text(banner.description or "")))
                    await msg.edit_media(media=media, reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING))
                else:
                    await _replace_with_photo(
                        msg,
                        photo=banner.photo,
                        caption=_cap(_safe_text(banner.description or "")),
                        reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
                    )
            else:
                if msg.photo:
                    await msg.edit_caption(
                        caption=_cap(_safe_text(banner.description or "")),
                        reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
                    )
                else:
                    await msg.edit_text(
                        text=_safe_text(banner.description or ""),
                        reply_markup=kb_level0(labels, enable_booking=settings.ENABLE_BOOKING),
                    )
            await call.answer()
            return

        # -------------------------
        # LEVEL 1: список разделов
        # -------------------------
        if callback_data.level == 1 and callback_data.page == "sections":
            sections = await orm_get_sections(session)

            text = ui_msg("sections_title", "📚 Разделы:")

            labels = ui_labels()

            if msg.photo:
                await msg.edit_caption(caption=text, reply_markup=kb_sections(sections, labels))
            else:
                await msg.edit_text(text=text, reply_markup=kb_sections(sections, labels))

            await call.answer()
            return

        

        # -------------------------
        # LEVEL 2: список ContentItem в разделе (пагинация)
        # -------------------------
        if callback_data.level == 2 and callback_data.page == "section":
            section_id = callback_data.section
            if not section_id:
                await call.answer("Нет section id", show_alert=True)
                return

            section = await orm_get_section(session, section_id)
            section_title = section.title if section else f"Раздел #{section_id}"
            page_num = callback_data.p or 1
            page = await orm_get_items_page(session, section_id=section_id, page=page_num, per_page=6)

            if not page.items:
                text = f"Пока пусто в разделе «{section_title}»."
                kb = get_inline_buttons(
                    btns={
                        labels["to_sections"]: MenuCB(level=1, page="sections").pack(),
                        labels["home"]: MenuCB(level=0, page="main").pack(),
                    },
                    sizes=(2,),
                )
                if msg.photo:
                    await msg.edit_caption(caption=text, reply_markup=kb)
                else:
                    await msg.edit_text(text=text, reply_markup=kb)

                await call.answer()
                return

            text = f"🧩 {section_title}\nСтр. {page.page}/{page.pages}"
            labels = ui_labels()
            kb = kb_items_list(section_id, page, labels)

            if msg.photo:
                await msg.edit_caption(caption=text, reply_markup=kb)
            else:
                await msg.edit_text(text=text, reply_markup=kb)

            await call.answer()
            return

        # -------------------------
        # LEVEL 3: карточка ContentItem (один элемент)
        # -------------------------
        if callback_data.level == 3 and callback_data.page == "item":
            section_id = callback_data.section
            item_id = callback_data.item
            page_num = callback_data.p or 1

            if not section_id or not item_id:
                await call.answer("Нет данных item/section", show_alert=True)
                return

            item = await orm_get_item(session, item_id)
            if not item:
                await call.answer("Элемент не найден", show_alert=True)
                return

            # клавиатура для карточки
            kb = get_inline_buttons(
                btns={
                    labels["back_to_list"]: MenuCB(level=2, page="section", section=section_id, p=page_num).pack(),
                    labels["to_sections"]: MenuCB(level=1, page="sections").pack(),
                    labels["home"]: MenuCB(level=0, page="main").pack(),
                },
                sizes=(1, 2),
            )

            title = item.title or "Без названия"
            body = item.body or ""
            text = _safe_text(f"<b>{title}</b>\n\n{body}".strip())

            if item.photo:
                caption = _cap(text)
                if msg.photo:
                    media = InputMediaPhoto(media=item.photo, caption=caption)
                    await msg.edit_media(media=media, reply_markup=kb)
                else:
                    await _replace_with_photo(
                        msg,
                        photo=item.photo,
                        caption=caption,
                        reply_markup=kb,
                    )
            else:
                # без фото — правим текст/подпись
                if msg.photo:
                    await msg.edit_caption(caption=text, reply_markup=kb)
                else:
                    await msg.edit_text(text=text, reply_markup=kb)

            await call.answer()
            return

        await call.answer("Неизвестное действие", show_alert=False)

    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            logger.warning("Menu edit failed: %s", e)
        await call.answer()
