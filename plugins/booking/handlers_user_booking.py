from __future__ import annotations

import re
from datetime import date

from aiogram import F, Router, types
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from sqlalchemy.ext.asyncio import AsyncSession

from common.ui import ui_labels
from database.orm_query import (
    orm_cancel_user_booking,
    orm_create_booking_for_slot,
    orm_get_or_create_user,
    orm_get_service,
    orm_get_services,
    orm_get_timeslot,
    orm_get_timeslots_by_day,
    orm_get_timeslots_days,
    orm_get_user_booking,
    orm_get_user_bookings,
    orm_set_user_phone,
)
from filters.chat_types import ChatTypeFilter
from keyboards.callbacks import BookingCB
from keyboards.inline import (
    kb_booking_confirm,
    kb_booking_days,
    kb_booking_empty,
    kb_booking_my_card,
    kb_booking_my_list,
    kb_booking_resume,
    kb_booking_services,
    kb_booking_success,
    kb_booking_times,
)
from plugins.booking.statuses import booking_status_text

booking_user_router = Router()
booking_user_router.message.filter(ChatTypeFilter(["private"]))

PHONE_RE = re.compile(r"^[+]?\d{7,15}$")


class BookingContactFSM(StatesGroup):
    waiting_phone = State()


def _customer_name(from_user: types.User) -> str | None:
    name = " ".join(x for x in [from_user.first_name, from_user.last_name] if x).strip()
    if not name and from_user.username:
        name = f"@{from_user.username}"
    return (name[:150] if name else None)


def _normalize_phone(raw: str) -> str | None:
    value = re.sub(r"[^\d+]", "", (raw or "").strip())
    if value.count("+") > 1 or ("+" in value and not value.startswith("+")):
        return None
    digits = value[1:] if value.startswith("+") else value
    if not digits:
        return None
    normalized = f"+{digits}" if value.startswith("+") else digits
    if not PHONE_RE.match(normalized):
        return None
    return normalized[:30]


def _phone_request_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Отправить телефон", request_contact=True)],
            [KeyboardButton(text="Отмена")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Отправьте номер телефона",
    )




async def _finalize_booking(
    session: AsyncSession,
    *,
    tg_id: int,
    service_id: int,
    day_iso: str,
    slot_id: int,
    customer_name: str | None,
    customer_phone: str | None,
) -> tuple[bool, str]:
    s = await orm_get_service(session, service_id)
    slot = await orm_get_timeslot(session, slot_id)
    if not s or not slot:
        return False, "Данные устарели"

    try:
        d = date.fromisoformat(day_iso)
    except ValueError:
        return False, "Некорректная дата"

    if slot.service_id != s.id or slot.day != d:
        return False, "Данные устарели"

    booking = await orm_create_booking_for_slot(
        session,
        tg_id=tg_id,
        slot_id=slot.id,
        customer_name=customer_name,
        customer_phone=customer_phone,
    )
    if not booking:
        return False, "Это время уже занято 😕"

    customer_name_text = customer_name or "—"
    customer_phone_text = customer_phone or "—"
    status_text = booking_status_text(booking.status)
    return (
        True,
        (
            f"✅ Запись создана!\n\n"
            f"Услуга: {s.title}\n"
            f"Дата: {d.strftime('%d.%m.%Y')}\n"
            f"Время: {slot.start_time.strftime('%H:%M')}\n"
            f"Имя: {customer_name_text}\n"
            f"Телефон: {customer_phone_text}\n\n"
            f"Статус: {status_text}"
        ),
    )


async def _edit_or_send(
    msg: types.Message,
    *,
    text: str,
    kb: types.InlineKeyboardMarkup | None,
) -> None:
    try:
        if msg.photo:
            await msg.edit_caption(caption=text, reply_markup=kb)
        else:
            await msg.edit_text(text=text, reply_markup=kb)
    except TelegramBadRequest:
        await msg.answer(text, reply_markup=kb)


async def _clear_inline_markup(msg: types.Message) -> None:
    try:
        await msg.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        pass


def _booking_card_text(booking) -> str:
    service_title = booking.service.title if booking.service else f"#{booking.service_id}"
    slot = booking.slot
    if slot:
        date_text = slot.day.strftime("%d.%m.%Y")
        time_text = slot.start_time.strftime("%H:%M")
    else:
        date_text = "—"
        time_text = "—"

    status_text = booking_status_text(booking.status)

    return (
        f"🧾 Запись #{booking.id}\n\n"
        f"Услуга: {service_title}\n"
        f"Дата: {date_text}\n"
        f"Время: {time_text}\n"
        f"Статус: {status_text}"
    )





async def show_services_screen(msg: types.Message, session: AsyncSession) -> None:
    """Для inline-кнопок: редактируем текущий ‘экран’."""
    services = await orm_get_services(session, include_inactive=False)

    if not services:
        text = "Пока нет доступных услуг."
        kb = None
    else:
        text = "📅 Выберите услугу:"
        labels = ui_labels()
        kb = kb_booking_services(services, labels)

    try:
        if msg.photo:
            await msg.edit_caption(caption=text, reply_markup=kb)
        else:
            await msg.edit_text(text=text, reply_markup=kb)
    except TelegramBadRequest:
        # если экран редактировать нельзя — шлём новым сообщением
        await msg.answer(text, reply_markup=kb)


@booking_user_router.message(Command("booking"))
async def booking_cmd(message: types.Message, session: AsyncSession):
    services = await orm_get_services(session, include_inactive=False)
    if not services:
        labels = ui_labels()
        await message.answer(
            "Пока нет доступных услуг.",
            reply_markup=kb_booking_empty(labels),
        )
        return

    labels = ui_labels()
    await message.answer("📅 Выбери услугу:", reply_markup=kb_booking_services(services, labels))


@booking_user_router.message(Command("mybookings"))
async def mybookings_cmd(message: types.Message, session: AsyncSession) -> None:
    from_user = message.from_user
    if not from_user:
        await message.answer("Не удалось определить пользователя.")
        return

    labels = ui_labels()

    bookings = await orm_get_user_bookings(session, tg_id=from_user.id, active_only=True)
    if not bookings:
        services = await orm_get_services(session, include_inactive=False)
        kb = kb_booking_services(services, labels) if services else kb_booking_empty(labels)
        await message.answer(
            "У тебя пока нет активных записей.",
            reply_markup=kb,
        )
        return

    await message.answer("📖 Твои активные записи:", reply_markup=kb_booking_my_list(bookings, labels))


@booking_user_router.message(F.text.casefold() == "букинг")
async def booking_text(message: types.Message, session: AsyncSession) -> None:
    services = await orm_get_services(session, include_inactive=False)
    if not services:
        labels = ui_labels()
        await message.answer(
            "Пока нет доступных услуг.",
            reply_markup=kb_booking_empty(labels),
        )
        return

    labels = ui_labels()
    await message.answer("📅 Выбери услугу:", reply_markup=kb_booking_services(services, labels))


@booking_user_router.callback_query(BookingCB.filter())
async def booking_callbacks(
    call: types.CallbackQuery,
    callback_data: BookingCB,
    session: AsyncSession,
    state: FSMContext,
):
    msg = call.message
    if not isinstance(msg, types.Message):
        await call.answer()
        return

    action = callback_data.action

    labels = ui_labels()

    if not call.from_user:
        await call.answer("Не удалось определить пользователя", show_alert=True)
        return

    current_state = await state.get_state()
    if current_state == BookingContactFSM.waiting_phone.state:
        await call.answer(
            "Сначала отправь номер телефона или нажми «Отмена».",
            show_alert=True,
        )
        return

    # 1) список услуг
    if action == "services":
        services = await orm_get_services(session, include_inactive=False)
        if not services:
            await _edit_or_send(
                msg,
                text="Пока нет доступных услуг.",
                kb=kb_booking_empty(labels),
            )
            await call.answer()
            return
        await _edit_or_send(msg, text="📅 Выбери услугу:", kb=kb_booking_services(services, labels))
        await call.answer()
        return

    # 1.1) мои записи
    if action == "my":
        bookings = await orm_get_user_bookings(session, tg_id=call.from_user.id, active_only=True)
        if not bookings:
            services = await orm_get_services(session, include_inactive=False)
            kb = kb_booking_services(services, labels) if services else kb_booking_empty(labels)
            await _edit_or_send(
                msg,
                text="У тебя пока нет активных записей.",
                kb=kb,
            )
            await call.answer()
            return

        await _edit_or_send(msg, text="📖 Твои активные записи:", kb=kb_booking_my_list(bookings, labels))
        await call.answer()
        return

    # 1.2) карточка одной записи
    if action == "my_open" and callback_data.booking:
        booking = await orm_get_user_booking(
            session,
            booking_id=callback_data.booking,
            tg_id=call.from_user.id,
        )
        if not booking:
            await call.answer("Запись не найдена", show_alert=True)
            return

        await _edit_or_send(msg, text=_booking_card_text(booking), kb=kb_booking_my_card(booking.id, labels))
        await call.answer()
        return

    # 1.3) отмена записи
    if action == "cancel" and callback_data.booking:
        booking = await orm_get_user_booking(
            session,
            booking_id=callback_data.booking,
            tg_id=call.from_user.id,
        )
        if not booking:
            await call.answer("Запись не найдена", show_alert=True)
            return

        cancelled = await orm_cancel_user_booking(
            session,
            booking_id=booking.id,
            tg_id=call.from_user.id,
        )
        if not cancelled:
            await call.answer("Запись уже неактивна", show_alert=True)
            return

        rest = await orm_get_user_bookings(session, tg_id=call.from_user.id, active_only=True)
        if rest:
            text = f"❌ Запись #{booking.id} отменена.\n\n📖 Оставшиеся активные записи:"
            kb = kb_booking_my_list(rest, labels)
        else:
            services = await orm_get_services(session, include_inactive=False)
            text = f"❌ Запись #{booking.id} отменена.\nАктивных записей больше нет."
            kb = kb_booking_services(services, labels) if services else kb_booking_empty(labels)

        await _edit_or_send(
            msg,
            text=text,
            kb=kb,
        )
        await call.answer("Запись отменена ✅")
        return

    # 2) список дат по услуге
    if action == "days" and callback_data.service:
        s = await orm_get_service(session, callback_data.service)
        if not s or not s.is_active:
            await call.answer("Услуга недоступна", show_alert=True)
            return

        days = await orm_get_timeslots_days(session, service_id=s.id)
        if not days:
            services = await orm_get_services(session, include_inactive=False)
            kb = kb_booking_services(services, labels) if services else kb_booking_empty(labels)
            await _edit_or_send(
                msg,
                text=f"🧾 {s.title}\n\nНет свободных дат.",
                kb=kb,
            )
            await call.answer()
            return

        await _edit_or_send(
            msg,
            text=f"🧾 {s.title}\n\nВыбери дату:",
            kb=kb_booking_days(s.id, days, labels),
        )
        await call.answer()
        return

    # 3) список времени по дате
    if action == "times" and callback_data.service and callback_data.day:
        s = await orm_get_service(session, callback_data.service)
        if not s or not s.is_active:
            await call.answer("Услуга недоступна", show_alert=True)
            return

        try:
            d = date.fromisoformat(callback_data.day)
        except ValueError:
            await call.answer("Некорректная дата", show_alert=True)
            return

        slots = await orm_get_timeslots_by_day(session, service_id=s.id, day=d)
        if not slots:
            days = await orm_get_timeslots_days(session, service_id=s.id)
            await _edit_or_send(
                msg,
                text=f"🧾 {s.title}\n\nНа {d.strftime('%d.%m.%Y')} нет свободного времени.",
                kb=kb_booking_days(s.id, days, labels),
            )
            await call.answer()
            return

        await _edit_or_send(
            msg,
            text=f"🧾 {s.title}\n\nДата: {d.strftime('%d.%m.%Y')}\nВыбери время:",
            kb=kb_booking_times(s.id, callback_data.day, slots, labels),
        )
        await call.answer()
        return

    # 4) confirm: показываем экран подтверждения
    if action == "confirm" and callback_data.service and callback_data.day and callback_data.slot:
        s = await orm_get_service(session, callback_data.service)
        slot = await orm_get_timeslot(session, callback_data.slot)
        if not s or not slot:
            await call.answer("Данные устарели", show_alert=True)
            return

        try:
            d = date.fromisoformat(callback_data.day)
        except ValueError:
            await call.answer("Некорректная дата", show_alert=True)
            return

        if slot.service_id != s.id or slot.day != d:
            await call.answer("Данные устарели", show_alert=True)
            return

        if slot.is_booked or (not slot.is_active):
            await call.answer("Это время уже занято", show_alert=True)
            return

        await _edit_or_send(
            msg,
            text=(
                f"Подтверждаешь запись?\n\n"
                f"Услуга: {s.title}\n"
                f"Дата: {d.strftime('%d.%m.%Y')}\n"
                f"Время: {slot.start_time.strftime('%H:%M')}"
            ),
            kb=kb_booking_confirm(s.id, callback_data.day, slot.id, labels),
        )
        await call.answer()
        return

    # 5) commit: финально создаём запись
    if action == "commit" and callback_data.service and callback_data.day and callback_data.slot:
        user = await orm_get_or_create_user(
            session,
            tg_id=call.from_user.id,
            first_name=call.from_user.first_name,
            last_name=call.from_user.last_name,
        )
        name = _customer_name(call.from_user)
        phone = _normalize_phone(user.phone or "")

        if not phone:
            await state.set_state(BookingContactFSM.waiting_phone)
            await state.update_data(
                service_id=callback_data.service,
                day=callback_data.day,
                slot_id=callback_data.slot,
                customer_name=name,
            )

            await _clear_inline_markup(msg)

            await msg.answer(
                "Чтобы завершить запись, отправь номер телефона.\n"
                "Можно нажать кнопку ниже или ввести номер вручную.",
                reply_markup=_phone_request_kb(),
            )
            await call.answer()
            return

        ok, text = await _finalize_booking(
            session,
            tg_id=call.from_user.id,
            service_id=callback_data.service,
            day_iso=callback_data.day,
            slot_id=callback_data.slot,
            customer_name=name,
            customer_phone=phone,
        )
        if not ok:
            await call.answer(text, show_alert=True)
            return

        await state.clear()

        labels = ui_labels()
        success_kb = kb_booking_success(labels)

        await _edit_or_send(
            msg,
            text=text,
            kb=success_kb,
        )
        await call.answer()
        return

    await call.answer("Неизвестное действие", show_alert=True)


@booking_user_router.message(BookingContactFSM.waiting_phone, F.contact)
async def booking_contact_phone(
    message: types.Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    from_user = message.from_user
    if not from_user:
        await message.answer("Не удалось определить пользователя.", reply_markup=ReplyKeyboardRemove())
        return

    contact = message.contact
    if not contact:
        await message.answer("Не удалось прочитать контакт. Попробуй ещё раз.")
        return

    if contact.user_id and contact.user_id != from_user.id:
        await message.answer("Отправь, пожалуйста, свой номер телефона.")
        return

    phone = _normalize_phone(contact.phone_number or "")
    if not phone:
        await message.answer("Не удалось распознать номер. Введи вручную в формате +79991234567.")
        return

    await _finish_booking_with_phone(
        message=message,
        state=state,
        session=session,
        phone=phone,
    )


@booking_user_router.message(BookingContactFSM.waiting_phone, F.text.casefold() == "отмена")
async def booking_contact_cancel(message: types.Message, state: FSMContext) -> None:
    await state.clear()

    labels = ui_labels()
    resume_kb = kb_booking_resume(labels)

    await message.answer(
        "Ок, запись не завершена.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer(
        "Что дальше?",
        reply_markup=resume_kb,
    )


@booking_user_router.message(BookingContactFSM.waiting_phone, F.text)
async def booking_contact_phone_text(
    message: types.Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    from_user = message.from_user
    if not from_user:
        await message.answer("Не удалось определить пользователя.", reply_markup=ReplyKeyboardRemove())
        return

    phone = _normalize_phone(message.text or "")
    if not phone:
        await message.answer(
            "Некорректный номер.\n"
            "Введи в формате +79991234567 или нажми кнопку «Отправить телефон».",
        )
        return

    await _finish_booking_with_phone(
        message=message,
        state=state,
        session=session,
        phone=phone,
    )


async def _finish_booking_with_phone(
    *,
    message: types.Message,
    state: FSMContext,
    session: AsyncSession,
    phone: str,
) -> None:
    from_user = message.from_user
    if not from_user:
        await message.answer(
            "Не удалось определить пользователя.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return

    data = await state.get_data()
    service_id = int(data.get("service_id") or 0)
    day_iso = str(data.get("day") or "")
    slot_id = int(data.get("slot_id") or 0)
    name = str(data.get("customer_name") or "") or _customer_name(from_user)

    labels = ui_labels()
    success_kb = kb_booking_success(labels)
    resume_kb = kb_booking_resume(labels)

    if not service_id or not day_iso or not slot_id:
        await state.clear()
        await message.answer(
            "Сессия записи устарела.",
            reply_markup=ReplyKeyboardRemove(),
        )
        await message.answer(
            "Что дальше?",
            reply_markup=resume_kb,
        )
        return

    await orm_set_user_phone(session, tg_id=from_user.id, phone=phone)

    ok, text = await _finalize_booking(
        session,
        tg_id=from_user.id,
        service_id=service_id,
        day_iso=day_iso,
        slot_id=slot_id,
        customer_name=name,
        customer_phone=phone,
    )
    await state.clear()

    if not ok:
        await message.answer(
            text,
            reply_markup=ReplyKeyboardRemove(),
        )
        await message.answer(
            "Попробуй выбрать другое время или вернуться на главную.",
            reply_markup=resume_kb,
        )
        return

    await message.answer(
        text,
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer(
        "Что дальше?",
        reply_markup=success_kb,
    )
