from __future__ import annotations

from aiogram.filters.callback_data import CallbackData


class MenuCB(CallbackData, prefix="m"):
    level: int
    page: str = "main"
    section: int | None = None
    item: int | None = None
    p: int = 1
    action: str | None = None


class BookingCB(CallbackData, prefix="b"):
    action: str
    service_id: int | None = None
    day: str | None = None
    slot_id: int | None = None
    booking_id: int | None = None