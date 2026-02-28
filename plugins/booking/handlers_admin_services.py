from __future__ import annotations

import logging
from decimal import Decimal, InvalidOperation

from aiogram import F, Router, types
from aiogram.filters import Command, StateFilter
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession

from filters.chat_types import ChatTypeFilter, IsAdmin
from keyboards.admin_reply import ADMIN_KB  # твоя основная админ reply-клава
from keyboards.inline import (
    ServiceAdminCB,
    kb_services_admin_list,
    kb_service_admin_card,
)
from database.orm_query import (
    orm_add_service,
    orm_delete_service,
    orm_get_service,
    orm_get_services,
    orm_toggle_service_active,
    orm_update_service,
    orm_service_has_dependencies,
)

logger = logging.getLogger(__name__)

services_admin_router = Router()
services_admin_router.message.filter(ChatTypeFilter(["private"]), IsAdmin())
services_admin_router.callback_query.filter(IsAdmin())


class AddService(StatesGroup):
    title = State()
    description = State()
    price = State()


class EditService(StatesGroup):
    title = State()
    description = State()
    price = State()


def _format_price(p: Decimal | None) -> str:
    if p is None:
        return "—"
    return f"{Decimal(str(p)):.2f}"


async def _edit_or_send(
    msg: types.Message,
    *,
    text: str,
    kb: types.InlineKeyboardMarkup,
) -> None:
    try:
        if msg.photo:
            await msg.edit_caption(caption=text, reply_markup=kb)
        else:
            await msg.edit_text(text=text, reply_markup=kb)
    except TelegramBadRequest:
        await msg.answer(text, reply_markup=kb)


async def _show_services_list(message: types.Message, session: AsyncSession, *, show: int) -> None:
    services = await orm_get_services(session, include_inactive=bool(show))
    text = "🧾 Услуги:"
    kb = kb_services_admin_list(services, show=show)
    await message.answer(text, reply_markup=kb)


@services_admin_router.message(Command("admin"))
async def admin_home(message: types.Message):
    await message.answer("Админ-панель:", reply_markup=ADMIN_KB)


@services_admin_router.message(F.text == "Услуги")
async def services_entry(message: types.Message, session: AsyncSession):
    await _show_services_list(message, session, show=0)


@services_admin_router.callback_query(F.data == "admin_home")
async def back_to_admin(call: types.CallbackQuery):
    await call.answer()
    if call.message:
        await call.message.answer("Админ-панель:", reply_markup=ADMIN_KB)


@services_admin_router.callback_query(ServiceAdminCB.filter())
async def services_callbacks(
    call: types.CallbackQuery,
    callback_data: ServiceAdminCB,
    session: AsyncSession,
    state: FSMContext,
):
    msg = call.message
    if not isinstance(msg, types.Message):
        await call.answer()
        return

    show = int(callback_data.show or 0)

    if callback_data.action == "list":
        services = await orm_get_services(session, include_inactive=bool(show))
        await _edit_or_send(msg, text="🧾 Услуги:", kb=kb_services_admin_list(services, show=show))
        await call.answer()
        return

    if callback_data.action == "open" and callback_data.service_id:
        s = await orm_get_service(session, callback_data.service_id)
        if not s:
            await call.answer("Не найдено", show_alert=True)
            return

        text = (
            f"<b>{s.title}</b>\n\n"
            f"{(s.description or '').strip()}\n\n"
            f"Цена: {_format_price(s.price)}"
        ).strip()

        
        await _edit_or_send(
            msg,
            text=text,
            kb=kb_service_admin_card(s.id, is_active=s.is_active, show=show),
        )
        await call.answer()
        return

    if callback_data.action == "toggle" and callback_data.service_id:
        await orm_toggle_service_active(session, callback_data.service_id)
        s = await orm_get_service(session, callback_data.service_id)
        await call.answer("Готово ✅")
        if s:
            text = (
                f"<b>{s.title}</b>\n\n"
                f"{(s.description or '').strip()}\n\n"
                f"Цена: {_format_price(s.price)}"
            ).strip()
            await _edit_or_send(
                msg,
                text=text,
                kb=kb_service_admin_card(s.id, is_active=s.is_active, show=show),
            )
        return

    if callback_data.action == "del" and callback_data.service_id:
        has_deps = await orm_service_has_dependencies(session, callback_data.service_id)
        if has_deps:
            await call.answer(
                "Нельзя удалить услугу: есть слоты или записи. Сначала выключи/очисти их.",
                show_alert=True,
            )
            return

        await orm_delete_service(session, callback_data.service_id)
        await call.answer("Удалено ✅")

        services = await orm_get_services(session, include_inactive=bool(show))
        await _edit_or_send(msg, text="🧾 Услуги:", kb=kb_services_admin_list(services, show=show))
        return

    if callback_data.action == "add":
        await state.clear()
        await state.update_data(show=show)
        await state.set_state(AddService.title)
        await call.answer()
        if call.message:
            await call.message.answer("Введите название услуги:", reply_markup=types.ReplyKeyboardRemove())
        return

    if callback_data.action == "edit" and callback_data.service_id:
        s = await orm_get_service(session, callback_data.service_id)
        if not s:
            await call.answer("Не найдено", show_alert=True)
            return
        await state.clear()
        await state.update_data(
            service_id=s.id,
            show=show,
            old_title=s.title,
            old_description=s.description or "",
            old_price=str(s.price) if s.price is not None else "",
        )
        await state.set_state(EditService.title)
        await call.answer()
        if call.message:
            await call.message.answer(
                "✏️ Редактирование услуги\n"
                "Введите новый title.\n"
                "Правила: '.' оставить старое, /отмена — выйти.",
                reply_markup=types.ReplyKeyboardRemove(),
            )
        return

    await call.answer("Неизвестное действие", show_alert=True)


# ----------------------------
# FSM: ADD SERVICE
# ----------------------------

@services_admin_router.message(AddService.title, F.text)
async def add_svc_title(message: types.Message, state: FSMContext):
    title = (message.text or "").strip()
    if not title:
        await message.answer("Название не может быть пустым.")
        return
    await state.update_data(title=title)
    await state.set_state(AddService.description)
    await message.answer("Введите описание или '.' чтобы пропустить:")


@services_admin_router.message(AddService.description, F.text)
async def add_svc_desc(message: types.Message, state: FSMContext):
    desc = (message.text or "").strip()
    await state.update_data(description=None if desc == "." else desc)
    await state.set_state(AddService.price)
    await message.answer("Введите цену (число) или '.' чтобы без цены:")


@services_admin_router.message(AddService.price, F.text)
async def add_svc_price(message: types.Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    raw = (message.text or "").strip()

    price: Decimal | None = None
    if raw != ".":
        try:
            price = Decimal(raw.replace(",", ".").strip())
        except InvalidOperation:
            await message.answer("Цена должна быть числом. Пример: 1500 или 1500.50, либо '.'")
            return

    await orm_add_service(
        session,
        title=str(data["title"]),
        description=data.get("description"),
        price=price,
    )

    show = int(data.get("show", 0) or 0)
    await state.clear()
    await message.answer("✅ Услуга добавлена.", reply_markup=ADMIN_KB)
    # можно сразу показать список:
    await _show_services_list(message, session, show=show)


# ----------------------------
# FSM: EDIT SERVICE
# ----------------------------

@services_admin_router.message(EditService.title, F.text)
async def edit_svc_title(message: types.Message, state: FSMContext):
    data = await state.get_data()
    text = (message.text or "").strip()
    if text == ".":
        text = str(data.get("old_title", "")).strip()
    if not text:
        await message.answer("Title не может быть пустым.")
        return
    await state.update_data(title=text)
    await state.set_state(EditService.description)
    await message.answer("Введите описание или '.' чтобы оставить старое (или пусто чтобы очистить):")


@services_admin_router.message(EditService.description, F.text)
async def edit_svc_desc(message: types.Message, state: FSMContext):
    data = await state.get_data()
    text = (message.text or "")
    if text.strip() == ".":
        text = str(data.get("old_description", ""))
    await state.update_data(description=text)
    await state.set_state(EditService.price)
    await message.answer("Введите цену, '.' оставить старую, '-' убрать цену:")


@services_admin_router.message(EditService.price, F.text)
async def edit_svc_price(message: types.Message, state: FSMContext, session: AsyncSession):
    data = await state.get_data()
    raw = (message.text or "").strip()

    if raw == ".":
        old = str(data.get("old_price", "")).strip()
        price = Decimal(old) if old else None
    elif raw == "-":
        price = None
    else:
        try:
            price = Decimal(raw.replace(",", ".").strip())
        except InvalidOperation:
            await message.answer("Цена должна быть числом. Пример: 1500 или 1500.50, либо '.' или '-'")
            return

    service_id = int(data["service_id"])
    await orm_update_service(
        session,
        service_id,
        title=str(data.get("title")),
        description=data.get("description"),
        price=price,
    )

    show = int(data.get("show", 0) or 0)
    await state.clear()
    await message.answer("✅ Услуга обновлена.", reply_markup=ADMIN_KB)
    await _show_services_list(message, session, show=show)


# ----------------------------
# FSM: CANCEL
# ----------------------------

@services_admin_router.message(StateFilter("*"), Command("отмена"))
@services_admin_router.message(StateFilter("*"), F.text.casefold() == "отмена")
async def svc_cancel(message: types.Message, state: FSMContext):
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer("Ок, отменено.", reply_markup=ADMIN_KB)

