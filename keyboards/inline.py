from __future__ import annotations

from typing import Mapping, cast

from aiogram import types
from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils.paginator import Page
from database.models import Section, ContentItem, Service, TimeSlot, Booking

from datetime import date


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


def kb_level0(
    labels: Mapping[str, str],
    *,
    enable_booking: bool = True,
) -> types.InlineKeyboardMarkup:
    btns: dict[str, str] = {}

    if enable_booking:
        btns["📅 Записаться"] = BookingCB(action="services").pack()
        btns["📖 Мои записи"] = BookingCB(action="my").pack()

    btns.update(
        {
            labels["sections"]: MenuCB(level=1, page="sections", action="sections").pack(),
            labels["about"]: MenuCB(level=0, page="about", action="page").pack(),
            labels["help"]: MenuCB(level=0, page="help", action="page").pack(),
            labels["contacts"]: MenuCB(level=0, page="contacts", action="page").pack(),
        }
    )

    if enable_booking:
        return get_inline_buttons(btns=btns, sizes=(2, 2, 2))
    return get_inline_buttons(btns=btns, sizes=(2, 2))


def kb_sections(
    sections: list[Section],
    labels: Mapping[str, str],
) -> types.InlineKeyboardMarkup:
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
            text=labels["home"],  # было "⬅️ Назад"
            callback_data=MenuCB(level=0, page="main").pack(),
        )
    )

    return cast(types.InlineKeyboardMarkup, keyboard.adjust(2).as_markup())


def kb_items_list(
    section_id: int,
    page: Page[ContentItem],
    labels: Mapping[str, str],
) -> types.InlineKeyboardMarkup:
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
            text=labels["to_sections"],  # было "⬅️ К разделам"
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

class SlotAdminCB(CallbackData, prefix="ts"):
    action: str               # "services" | "list" | "mode" | "open" | "add" | "edit" | "del" | "toggle_active" | "free" | "purge_ask" | "purge_do"
    service: int | None = None
    slot: int | None = None
    p: int = 1
    mode: int = 0

def kb_admin_services_for_slots(services: list[Service]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for s in services:
        kb.add(
            InlineKeyboardButton(
                text=f"🧾 {s.title}",
                callback_data=SlotAdminCB(action="list", service=s.id, p=1, mode=0).pack(),
            )
        )
    kb.row(
        InlineKeyboardButton(
            text="🧾 К карточкам услуг",
            callback_data=ServiceAdminCB(action="list", show=1).pack(),
        )
    )
    kb.row(InlineKeyboardButton(text="🏠 В админ-меню", callback_data=SlotAdminCB(action="home").pack()))
    return cast(types.InlineKeyboardMarkup, kb.adjust(1).as_markup())

def kb_admin_timeslots(service_id: int, page: Page[TimeSlot], *, mode: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    mode_text = {0: "✅ Свободные", 1: "🚫 Занятые", 2: "📦 Все"}.get(mode, "✅ Свободные")
    kb.row(
        InlineKeyboardButton(
            text=f"Режим: {mode_text}",
            callback_data=SlotAdminCB(action="mode", service=service_id, p=page.page, mode=mode).pack(),
        )
    )

    for slot in page.items:
        status = "✅" if (slot.is_active and not slot.is_booked) else ("🚫" if slot.is_booked else "⏸️")
        title = f"{status} {slot.day.isoformat()} {slot.start_time.strftime('%H:%M')}"
        kb.add(
            InlineKeyboardButton(
                text=title,
                callback_data=SlotAdminCB(action="open", service=service_id, slot=slot.id, p=page.page, mode=mode).pack(),
            )
        )
    kb.adjust(1)

    nav = []
    if page.has_prev:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=SlotAdminCB(action="list", service=service_id, p=page.prev_page or 1, mode=mode).pack()))
    if page.has_next:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=SlotAdminCB(action="list", service=service_id, p=page.next_page or (page.page + 1), mode=mode).pack()))
    if nav:
        kb.row(*nav)

    kb.row(
        InlineKeyboardButton(
            text="➕ Добавить слот",
            callback_data=SlotAdminCB(action="add", service=service_id, p=1, mode=mode).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(text="⬅️ К услугам (слоты)", callback_data=SlotAdminCB(action="services").pack()),
        InlineKeyboardButton(
            text="🧾 К карточкам услуг",
            callback_data=ServiceAdminCB(action="list", show=1).pack(),
        ),
    )
    return cast(types.InlineKeyboardMarkup, kb.as_markup())

def kb_admin_timeslot_card(
    service_id: int,
    slot_id: int,
    *,
    p: int,
    mode: int,
    is_active: bool,
    is_booked: bool,
    has_bookings: bool,
) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(text="✏️ Изменить", callback_data=SlotAdminCB(action="edit", service=service_id, slot=slot_id, p=p, mode=mode).pack()),
        InlineKeyboardButton(text=("⏸️ Выкл" if is_active else "▶️ Вкл"), callback_data=SlotAdminCB(action="toggle_active", service=service_id, slot=slot_id, p=p, mode=mode).pack()),
    )
    kb.row(
        InlineKeyboardButton(text="🗑️ Удалить", callback_data=SlotAdminCB(action="del", service=service_id, slot=slot_id, p=p, mode=mode).pack()),
    )

    if is_booked:
        kb.row(
            InlineKeyboardButton(text="🔓 Освободить слот", callback_data=SlotAdminCB(action="free", service=service_id, slot=slot_id, p=p, mode=mode).pack())
        )
    if has_bookings:
        kb.row(
            InlineKeyboardButton(
                text="🧹 Удалить с очисткой",
                callback_data=SlotAdminCB(action="purge_ask", service=service_id, slot=slot_id, p=p, mode=mode).pack(),
            )
        )

    kb.row(
        InlineKeyboardButton(text="⬅️ К списку", callback_data=SlotAdminCB(action="list", service=service_id, p=p, mode=mode).pack()),
    )

    return cast(types.InlineKeyboardMarkup, kb.as_markup())


def kb_admin_timeslot_purge_confirm(service_id: int, slot_id: int, *, p: int, mode: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(
            text="⚠️ Да, удалить с очисткой",
            callback_data=SlotAdminCB(action="purge_do", service=service_id, slot=slot_id, p=p, mode=mode).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text="⬅️ Назад к слоту",
            callback_data=SlotAdminCB(action="open", service=service_id, slot=slot_id, p=p, mode=mode).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text="⬅️ К списку",
            callback_data=SlotAdminCB(action="list", service=service_id, p=p, mode=mode).pack(),
        )
    )
    return cast(types.InlineKeyboardMarkup, kb.as_markup())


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

class BookingCB(CallbackData, prefix="b"):
    action: str               # "services" | "days" | "times" | "confirm" | "commit" | "my" | "my_open" | "cancel"
    service_id: int | None = None
    day: str | None = None    # "YYYY-MM-DD"
    slot_id: int | None = None
    booking_id: int | None = None



def kb_booking_services(services: list[Service], labels: Mapping[str, str]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for s in services:
        kb.add(
            InlineKeyboardButton(
                text=f"🧾 {s.title}",
                callback_data=BookingCB(action="days", service_id=s.id).pack(),
            )
        )
    kb.row(
        InlineKeyboardButton(
            text=labels["home_main"],
            callback_data=MenuCB(level=0, page="main").pack(),
        )
    )
    return cast(types.InlineKeyboardMarkup, kb.adjust(1).as_markup())


def kb_booking_days(service_id: int, days: list[date], labels: Mapping[str, str]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for d in days:
        kb.add(
            InlineKeyboardButton(
                text=d.strftime("%d.%m (%a)"),
                callback_data=BookingCB(action="times", service_id=service_id, day=d.isoformat()).pack(),
            )
        )
    kb.row(
        InlineKeyboardButton(text=labels["to_services"], callback_data=BookingCB(action="services").pack()),
        InlineKeyboardButton(text=labels["home_main"], callback_data=MenuCB(level=0, page="main").pack()),
    )
    return cast(types.InlineKeyboardMarkup, kb.adjust(2).as_markup())


def kb_booking_times(service_id: int, day_iso: str, slots: list[TimeSlot], labels: Mapping[str, str]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for s in slots:
        kb.add(
            InlineKeyboardButton(
                text=s.start_time.strftime("%H:%M"),
                callback_data=BookingCB(action="confirm", service_id=service_id, day=day_iso, slot_id=s.id).pack(),
            )
        )
    kb.row(
        InlineKeyboardButton(text=labels["to_days"], callback_data=BookingCB(action="days", service_id=service_id).pack()),
        InlineKeyboardButton(text=labels["home_main"], callback_data=MenuCB(level=0, page="main").pack()),
    )
    return cast(types.InlineKeyboardMarkup, kb.adjust(3).as_markup())


def kb_booking_confirm(service_id: int, day_iso: str, slot_id: int, labels: Mapping[str, str]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(
            text="✅ Подтвердить запись",
            callback_data=BookingCB(action="commit", service_id=service_id, day=day_iso, slot_id=slot_id).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(text=labels["back"], callback_data=BookingCB(action="times", service_id=service_id, day=day_iso).pack()),
        InlineKeyboardButton(text=labels["home_main"], callback_data=MenuCB(level=0, page="main").pack()),
    )
    return cast(types.InlineKeyboardMarkup, kb.adjust(1).as_markup())


def _booking_title(booking: Booking) -> str:
    service_title = booking.service.title if booking.service else f"Услуга #{booking.service_id}"
    if booking.slot:
        date_part = booking.slot.day.strftime("%d.%m.%Y")
        time_part = booking.slot.start_time.strftime("%H:%M")
        title = f"{date_part} {time_part} • {service_title}"
    else:
        title = f"Без слота • {service_title}"
    return title if len(title) <= 64 else title[:63] + "…"


def kb_booking_my_list(bookings: list[Booking], labels: Mapping[str, str]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for booking in bookings:
        kb.add(
            InlineKeyboardButton(
                text=_booking_title(booking),
                callback_data=BookingCB(action="my_open", booking_id=booking.id).pack(),
            )
        )
    kb.row(
        InlineKeyboardButton(text="📅 Новая запись", callback_data=BookingCB(action="services").pack()),
        InlineKeyboardButton(text=labels["home_main"], callback_data=MenuCB(level=0, page="main").pack()),
    )
    return cast(types.InlineKeyboardMarkup, kb.as_markup())


def kb_booking_my_card(booking_id: int, labels: Mapping[str, str]) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(
            text="❌ Отменить запись",
            callback_data=BookingCB(action="cancel", booking_id=booking_id).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(text=labels["to_my_bookings"], callback_data=BookingCB(action="my").pack()),
        InlineKeyboardButton(text=labels["home_main"], callback_data=MenuCB(level=0, page="main").pack()),
    )
    return cast(types.InlineKeyboardMarkup, kb.as_markup())

class ServiceAdminCB(CallbackData, prefix="svc"):
    action: str                 # "list" | "open" | "add" | "edit" | "del" | "toggle" | "slots" | "purge_ask" | "purge_do"
    service_id: int | None = None
    show: int = 0               # 0=только активные, 1=включая скрытые



def kb_services_admin_list(services: list[Service], *, show: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(
            text=("👁️ Скрытые: ВКЛ" if show else "👁️ Скрытые: ВЫКЛ"),
            callback_data=ServiceAdminCB(action="list", show=(0 if show else 1)).pack(),
        )
    )

    for s in services:
        prefix = "✅" if s.is_active else "🚫"
        kb.add(
            InlineKeyboardButton(
                text=f"{prefix} {s.title}",
                callback_data=ServiceAdminCB(action="open", service_id=s.id, show=show).pack(),
            )
        )

    kb.row(
        InlineKeyboardButton(
            text="➕ Добавить услугу",
            callback_data=ServiceAdminCB(action="add", show=show).pack(),
        )
    )

    kb.row(
        InlineKeyboardButton(
            text="🏠 В админ-меню",
            callback_data="admin_home",  # см. ниже как обработаем
        )
    )

    return cast(types.InlineKeyboardMarkup, kb.adjust(1).as_markup())


def kb_service_admin_card(service_id: int, *, is_active: bool, show: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(
            text="🕒 Слоты услуги",
            callback_data=ServiceAdminCB(action="slots", service_id=service_id, show=show).pack(),
        )
    )

    kb.row(
        InlineKeyboardButton(
            text=("🙈 Скрыть" if is_active else "👁️ Показать"),
            callback_data=ServiceAdminCB(action="toggle", service_id=service_id, show=show).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text="✏️ Редактировать",
            callback_data=ServiceAdminCB(action="edit", service_id=service_id, show=show).pack(),
        ),
        InlineKeyboardButton(
            text="🗑️ Удалить",
            callback_data=ServiceAdminCB(action="del", service_id=service_id, show=show).pack(),
        ),
    )
    kb.row(
        InlineKeyboardButton(
            text="🧹 Удалить с очисткой",
            callback_data=ServiceAdminCB(action="purge_ask", service_id=service_id, show=show).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text="⬅️ К списку",
            callback_data=ServiceAdminCB(action="list", show=show).pack(),
        )
    )

    return cast(types.InlineKeyboardMarkup, kb.as_markup())


def kb_service_admin_purge_confirm(service_id: int, *, show: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(
            text="⚠️ Да, удалить с очисткой",
            callback_data=ServiceAdminCB(action="purge_do", service_id=service_id, show=show).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text="⬅️ Назад к услуге",
            callback_data=ServiceAdminCB(action="open", service_id=service_id, show=show).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text="⬅️ К списку",
            callback_data=ServiceAdminCB(action="list", show=show).pack(),
        )
    )
    return cast(types.InlineKeyboardMarkup, kb.as_markup())


class BookingAdminCB(CallbackData, prefix="abk"):
    action: str                 # "home" | "list" | "mode" | "day_mode" | "open" | "confirm" | "cancel" | "done"
    booking_id: int | None = None
    p: int = 1
    mode: int = 0
    day_mode: int = 2


def _booking_mode_title(mode: int) -> str:
    return {
        0: "🆕 Новые",
        1: "✅ Подтв.",
        2: "🏁 Заверш.",
        3: "🚫 Отменённые",
        4: "📦 Все",
    }.get(mode, "🆕 Новые")


def _booking_status_short(status: str) -> str:
    return {
        "new": "🆕",
        "confirmed": "✅",
        "done": "🏁",
        "cancelled_by_user": "🚫",
        "cancelled_by_admin": "🚫",
    }.get(status, "❔")


def _booking_day_mode_title(day_mode: int) -> str:
    return {
        0: "🗓️ Будущие",
        1: "📜 Прошедшие",
        2: "🧾 Все даты",
    }.get(day_mode, "🧾 Все даты")


def _booking_admin_title(booking: Booking) -> str:
    service_title = booking.service.title if booking.service else f"Услуга #{booking.service_id}"
    if booking.slot:
        dt_text = f"{booking.slot.day.strftime('%d.%m')} {booking.slot.start_time.strftime('%H:%M')}"
    else:
        dt_text = "без слота"

    title = f"{_booking_status_short(booking.status)} {dt_text} • {service_title}"
    return title if len(title) <= 64 else title[:63] + "…"


def kb_admin_bookings(page: Page[Booking], *, mode: int, day_mode: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(
            text=f"Режим: {_booking_mode_title(mode)}",
            callback_data=BookingAdminCB(action="mode", p=page.page, mode=mode, day_mode=day_mode).pack(),
        )
    )
    kb.row(
        InlineKeyboardButton(
            text=f"Даты: {_booking_day_mode_title(day_mode)}",
            callback_data=BookingAdminCB(action="day_mode", p=page.page, mode=mode, day_mode=day_mode).pack(),
        )
    )

    for booking in page.items:
        kb.add(
            InlineKeyboardButton(
                text=_booking_admin_title(booking),
                callback_data=BookingAdminCB(action="open", booking_id=booking.id, p=page.page, mode=mode, day_mode=day_mode).pack(),
            )
        )
    kb.adjust(1)

    nav = []
    if page.has_prev:
        nav.append(
            InlineKeyboardButton(
                text="◀️",
                callback_data=BookingAdminCB(action="list", p=page.prev_page or 1, mode=mode, day_mode=day_mode).pack(),
            )
        )
    if page.has_next:
        nav.append(
            InlineKeyboardButton(
                text="▶️",
                callback_data=BookingAdminCB(action="list", p=page.next_page or (page.page + 1), mode=mode, day_mode=day_mode).pack(),
            )
        )
    if nav:
        kb.row(*nav)

    kb.row(InlineKeyboardButton(text="🏠 В админ-меню", callback_data=BookingAdminCB(action="home").pack()))
    return cast(types.InlineKeyboardMarkup, kb.as_markup())


def kb_admin_booking_card(booking_id: int, *, status: str, p: int, mode: int, day_mode: int) -> types.InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    active = status in {"new", "confirmed"}

    if status == "new":
        kb.row(
            InlineKeyboardButton(
                text="✅ Подтвердить",
                callback_data=BookingAdminCB(action="confirm", booking_id=booking_id, p=p, mode=mode, day_mode=day_mode).pack(),
            )
        )

    if active:
        kb.row(
            InlineKeyboardButton(
                text="🏁 Завершить",
                callback_data=BookingAdminCB(action="done", booking_id=booking_id, p=p, mode=mode, day_mode=day_mode).pack(),
            ),
            InlineKeyboardButton(
                text="❌ Отменить",
                callback_data=BookingAdminCB(action="cancel", booking_id=booking_id, p=p, mode=mode, day_mode=day_mode).pack(),
            ),
        )

    kb.row(
        InlineKeyboardButton(
            text="⬅️ К списку",
            callback_data=BookingAdminCB(action="list", p=p, mode=mode, day_mode=day_mode).pack(),
        ),
        InlineKeyboardButton(text="🏠 В админ-меню", callback_data=BookingAdminCB(action="home").pack()),
    )

    return cast(types.InlineKeyboardMarkup, kb.as_markup())
