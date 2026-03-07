from __future__ import annotations

import logging

from aiogram import Bot, F, Router, types
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from database.orm_query import (
    orm_admin_set_booking_status,
    orm_get_booking,
    orm_get_bookings_page,
)
from filters.chat_types import ChatTypeFilter, IsAdmin
from keyboards.admin_reply import ADMIN_KB
from keyboards.callbacks import BookingAdminCB
from keyboards.inline import kb_admin_booking_card, kb_admin_bookings

logger = logging.getLogger(__name__)

bookings_admin_router = Router()
bookings_admin_router.message.filter(ChatTypeFilter(["private"]), IsAdmin())
bookings_admin_router.callback_query.filter(IsAdmin())


def _status_human(status: str) -> str:
    return {
        "new": "новая",
        "confirmed": "подтверждена",
        "done": "завершена",
        "cancelled_by_user": "отменена клиентом",
        "cancelled_by_admin": "отменена администратором",
    }.get(status, status)


def _booking_text(booking) -> str:
    service_title = booking.service.title if booking.service else f"#{booking.service_id}"
    if booking.slot:
        day = booking.slot.day.strftime("%d.%m.%Y")
        tm = booking.slot.start_time.strftime("%H:%M")
    else:
        day = "—"
        tm = "—"

    customer_name = (booking.customer_name or "—").strip() or "—"
    customer_phone = (booking.customer_phone or "—").strip() or "—"

    return (
        f"<b>Запись #{booking.id}</b>\n\n"
        f"Статус: {_status_human(booking.status)}\n"
        f"Услуга: {service_title}\n"
        f"Дата: {day}\n"
        f"Время: {tm}\n\n"
        f"Клиент TG ID: <code>{booking.tg_id}</code>\n"
        f"Имя: {customer_name}\n"
        f"Телефон: {customer_phone}"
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


async def _show_bookings_list(
    msg: types.Message,
    *,
    session: AsyncSession,
    mode: int,
    day_mode: int,
    page_num: int,
) -> None:
    page = await orm_get_bookings_page(
        session,
        page=page_num,
        per_page=10,
        mode=mode,
        day_mode=day_mode,
    )
    text = f"🗂️ Записи клиентов\nСтр. {page.page}/{page.pages}"
    await _edit_or_send(msg, text=text, kb=kb_admin_bookings(page, mode=mode, day_mode=day_mode))


async def _show_booking_card(
    msg: types.Message,
    *,
    session: AsyncSession,
    booking_id: int,
    p: int,
    mode: int,
    day_mode: int,
) -> bool:
    booking = await orm_get_booking(session, booking_id)
    if not booking:
        return False
    await _edit_or_send(
        msg,
        text=_booking_text(booking),
        kb=kb_admin_booking_card(booking.id, status=booking.status, p=p, mode=mode, day_mode=day_mode),
    )
    return True


async def _notify_user_about_status_change(bot: Bot, booking) -> None:
    if booking.slot:
        day = booking.slot.day.strftime("%d.%m.%Y")
        tm = booking.slot.start_time.strftime("%H:%M")
    else:
        day = "—"
        tm = "—"

    service_title = booking.service.title if booking.service else f"#{booking.service_id}"
    text = (
        "ℹ️ Статус вашей записи обновлён администратором.\n\n"
        f"Запись: #{booking.id}\n"
        f"Услуга: {service_title}\n"
        f"Дата: {day}\n"
        f"Время: {tm}\n"
        f"Статус: {_status_human(booking.status)}"
    )
    try:
        await bot.send_message(chat_id=booking.tg_id, text=text)
    except Exception as e:
        logger.warning("User notify failed for booking #%s: %s", booking.id, e)


@bookings_admin_router.message(Command("bookings"))
@bookings_admin_router.message(F.text == "Записи")
async def bookings_entry(message: types.Message, session: AsyncSession):
    await _show_bookings_list(message, session=session, mode=0, day_mode=2, page_num=1)


@bookings_admin_router.callback_query(BookingAdminCB.filter())
async def bookings_callbacks(
    call: types.CallbackQuery,
    callback_data: BookingAdminCB,
    session: AsyncSession,
    bot: Bot,
):
    msg = call.message
    if not isinstance(msg, types.Message):
        await call.answer()
        return

    action = callback_data.action
    mode = int(callback_data.mode or 0)
    day_mode = int(callback_data.day_mode)
    page_num = int(callback_data.p or 1)

    if action == "home":
        await call.answer()
        await msg.answer("Админ-панель:", reply_markup=ADMIN_KB)
        return

    if action == "mode":
        new_mode = (mode + 1) % 5
        await call.answer()
        await _show_bookings_list(msg, session=session, mode=new_mode, day_mode=day_mode, page_num=1)
        return

    if action == "day_mode":
        new_day_mode = (day_mode + 1) % 3
        await call.answer()
        await _show_bookings_list(msg, session=session, mode=mode, day_mode=new_day_mode, page_num=1)
        return

    if action == "list":
        await call.answer()
        await _show_bookings_list(msg, session=session, mode=mode, day_mode=day_mode, page_num=page_num)
        return

    if action == "open":
        if not callback_data.booking_id:
            await call.answer("Нет booking_id", show_alert=True)
            return
        ok = await _show_booking_card(
            msg,
            session=session,
            booking_id=callback_data.booking_id,
            p=page_num,
            mode=mode,
            day_mode=day_mode,
        )
        if not ok:
            await call.answer("Запись не найдена", show_alert=True)
            return
        await call.answer()
        return

    if action in {"confirm", "cancel", "done"}:
        if not callback_data.booking_id:
            await call.answer("Нет booking_id", show_alert=True)
            return

        target_status = {
            "confirm": "confirmed",
            "cancel": "cancelled_by_admin",
            "done": "done",
        }[action]

        ok, reason, booking = await orm_admin_set_booking_status(
            session,
            booking_id=callback_data.booking_id,
            target_status=target_status,
        )
        if not ok:
            reason_text = {
                "not_found": "Запись не найдена",
                "bad_transition": "Действие недоступно для текущего статуса",
                "conflict": "Запись уже изменена, обнови список",
                "unknown_target": "Неизвестное действие",
            }.get(reason, "Не удалось изменить статус")
            await call.answer(reason_text, show_alert=True)
            return

        updated = booking if reason in {"updated", "noop"} else await orm_get_booking(session, callback_data.booking_id)
        if not updated:
            await call.answer("Запись не найдена", show_alert=True)
            return

        if reason == "updated":
            await call.answer("Статус обновлён ✅")
            await _notify_user_about_status_change(bot, updated)
        else:
            await call.answer("Без изменений")

        await _edit_or_send(
            msg,
            text=_booking_text(updated),
            kb=kb_admin_booking_card(
                updated.id,
                status=updated.status,
                p=page_num,
                mode=mode,
                day_mode=day_mode,
            ),
        )
        return

    await call.answer("Неизвестное действие", show_alert=True)
