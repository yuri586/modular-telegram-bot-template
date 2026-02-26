from __future__ import annotations

from typing import Mapping, cast

from aiogram import types
from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils.paginator import Page
from database.models import Section, ContentItem


# ----------------------------
# COMMON: inline buttons builder
# ----------------------------
def get_inline_buttons(
    *,
    btns: Mapping[str, str],
    sizes: tuple[int, ...] = (2,),
) -> types.InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    for text, value in btns.items():
        if value.startswith(("http://", "https://", "tg://")):
            keyboard.add(InlineKeyboardButton(text=text, url=value))
        else:
            keyboard.add(InlineKeyboardButton(text=text, callback_data=value))

    return cast(types.InlineKeyboardMarkup, keyboard.adjust(*sizes).as_markup())


# ----------------------------
# USER MENU CALLBACKS
# ----------------------------
class MenuCB(CallbackData, prefix="m"):
    level: int
    page: str = "main"         # main/about/help/contacts/sections/section/item
    section: int | None = None
    item: int | None = None
    p: int = 1                 # page for pagination
    action: str | None = None  # future: buy/add/del/inc/dec etc.


def kb_level0() -> types.InlineKeyboardMarkup:
    buttons = {
        "Разделы": MenuCB(level=1, page="sections").pack(),
        "О проекте": MenuCB(level=0, page="about").pack(),
        "Помощь": MenuCB(level=0, page="help").pack(),
        "Контакты": MenuCB(level=0, page="contacts").pack(),
    }
    return get_inline_buttons(btns=buttons, sizes=(2, 2))


def kb_sections(sections: list[Section]) -> types.InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    for s in sections:
        keyboard.add(
            InlineKeyboardButton(
                text=s.title,
                callback_data=MenuCB(level=2, page="section", section=s.id).pack(),
            )
        )

    keyboard.row(
        InlineKeyboardButton(
            text="⬅️ Назад",
            callback_data=MenuCB(level=0, page="main").pack(),
        )
    )

    return cast(types.InlineKeyboardMarkup, keyboard.adjust(2).as_markup())


def kb_items_list(section_id: int, page: Page[ContentItem]) -> types.InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()

    for item in page.items:
        keyboard.add(
            InlineKeyboardButton(
                text=item.title,
                callback_data=MenuCB(level=3, page="item", section=section_id, item=item.id, p=page.page).pack(),
            )
        )

    nav = []
    if page.has_prev:
        nav.append(
            InlineKeyboardButton(
                text="◀️",
                callback_data=MenuCB(level=2, page="section", section=section_id, p=page.prev_page or 1).pack(),
            )
        )
    if page.has_next:
        nav.append(
            InlineKeyboardButton(
                text="▶️",
                callback_data=MenuCB(level=2, page="section", section=section_id, p=page.next_page or (page.page + 1)).pack(),
            )
        )
    if nav:
        keyboard.row(*nav)

    keyboard.row(
        InlineKeyboardButton(
            text="⬅️ К разделам",
            callback_data=MenuCB(level=1, page="sections").pack(),
        )
    )

    return cast(types.InlineKeyboardMarkup, keyboard.adjust(1).as_markup())


# ----------------------------
# ADMIN CMS CALLBACKS
# ----------------------------
class AdminCB(CallbackData, prefix="ac"):
    action: str                 # "home" | "sections" | "items" | "toggle_mode" | "add" | "open" | "del" | "edit" | "toggle"
    section: int | None = None
    item: int | None = None
    p: int = 1                  # page for items list
    mode: int = 0  # 0=active, 1=hidden, 2=all


def kb_admin_sections(sections: list[Section]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    for s in sections:
        kb.add(
            InlineKeyboardButton(
                text=f"📁 {s.title}",
                callback_data=AdminCB(action="items", section=s.id, p=1, mode=0).pack(),
            )
        )

    kb.row(
        InlineKeyboardButton(
            text="🏠 В админ-меню",
            callback_data=AdminCB(action="home").pack(),
        )
    )

    return cast(types.InlineKeyboardMarkup, kb.adjust(2).as_markup())

def _mode_title(mode: int) -> str:
    return {0: "✅ Активные", 1: "🙈 Скрытые", 2: "📦 Все"}.get(mode, "✅ Активные")

def kb_admin_items(section_id: int, page: Page[ContentItem], *, mode: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(
            text=f"Режим: {_mode_title(mode)}",
            callback_data=AdminCB(action="toggle_mode", section=section_id, p=page.page, mode=mode).pack(),
        )
    )

    for it in page.items:
        prefix = "✅" if it.is_active else "🚫"
        kb.add(
            InlineKeyboardButton(
                text=f"{prefix} {it.title}",
                callback_data=AdminCB(action="open", section=section_id, item=it.id, p=page.page, mode=mode).pack(),
            )
        )

    kb.adjust(1)

    # pagination
    nav = []
    if page.has_prev:
        nav.append(
            InlineKeyboardButton(
                text="◀️",
                callback_data=AdminCB(action="items", section=section_id, p=page.prev_page or 1, mode=mode).pack(),
            )
        )
    if page.has_next:
        nav.append(
            InlineKeyboardButton(
                text="▶️",
                callback_data=AdminCB(action="items", section=section_id, p=page.next_page or (page.page + 1), mode=mode).pack(),
            )
        )
    if nav:
        kb.row(*nav)

    # actions
    kb.row(
        InlineKeyboardButton(
            text="➕ Добавить элемент",
            callback_data=AdminCB(action="add", section=section_id, p=page.page, mode=mode).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(text="⬅️ К разделам", callback_data=AdminCB(action="sections").pack()),
        InlineKeyboardButton(text="🏠 В админ-меню", callback_data=AdminCB(action="home").pack()),
    )

    return cast(types.InlineKeyboardMarkup, kb.as_markup())


def kb_admin_item_card(section_id: int, item_id: int, p: int, *, is_active: bool, mode: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(
            text="🗑️ Удалить",
            callback_data=AdminCB(action="del", section=section_id, item=item_id, p=p, mode=mode).pack(),
        ),
        InlineKeyboardButton(
            text="✏️ Редактировать",
            callback_data=AdminCB(action="edit", section=section_id, item=item_id, p=p, mode=mode).pack(),
        ),
    )

    kb.row(
        InlineKeyboardButton(
            text=("🙈 Скрыть" if is_active else "👁️ Показать"),
            callback_data=AdminCB(action="toggle", section=section_id, item=item_id, p=p, mode=mode).pack(),
        )
    )

    kb.row(
        InlineKeyboardButton(
            text="⬅️ К списку",
            callback_data=AdminCB(action="items", section=section_id, p=p, mode=mode).pack(),
        ),
        InlineKeyboardButton(text="🏠 В админ-меню", callback_data=AdminCB(action="home").pack()),
    )

    return cast(types.InlineKeyboardMarkup, kb.adjust(2).as_markup())