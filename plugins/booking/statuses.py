from __future__ import annotations


def booking_status_text(status: str) -> str:
    return {
        "new": "новая",
        "confirmed": "подтверждена",
        "done": "завершена",
        "cancelled_by_user": "отменена клиентом",
        "cancelled_by_admin": "отменена администратором",
    }.get(status, status)


def booking_status_icon(status: str) -> str:
    return {
        "new": "🆕",
        "confirmed": "✅",
        "done": "🏁",
        "cancelled_by_user": "🚫",
        "cancelled_by_admin": "🚫",
    }.get(status, "❔")