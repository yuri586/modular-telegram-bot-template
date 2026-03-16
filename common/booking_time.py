from __future__ import annotations

import os
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

_BOOKING_TIMEZONE = "BOOKING_TIMEZONE"
_DEFAULT_BOOKING_TIMEZONE = "UTC"


def booking_tz() -> ZoneInfo:
    tz_name = os.getenv(_BOOKING_TIMEZONE, _DEFAULT_BOOKING_TIMEZONE).strip() or _DEFAULT_BOOKING_TIMEZONE
    return ZoneInfo(tz_name)


def booking_now() -> datetime:
    # Наивный datetime в business timezone booking-слоя.
    # Здесь намеренно нет зависимости от полного app config/settings.
    return datetime.now(booking_tz()).replace(tzinfo=None)


def booking_today() -> date:
    return booking_now().date()


def booking_slot_dt(day: date, start_time: time) -> datetime:
    return datetime.combine(day, start_time)