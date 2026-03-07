from __future__ import annotations

from aiogram import Router

from common.capabilities import Caps


def is_enabled(caps: Caps) -> bool:
    return caps.booking


def get_routers() -> list[Router]:
    from plugins.booking.handlers_admin_booking import bookings_admin_router
    from plugins.booking.handlers_admin_services import services_admin_router
    from plugins.booking.handlers_admin_timeslots import timeslots_admin_router
    from plugins.booking.handlers_user_booking import booking_user_router

    return [
        booking_user_router,
        services_admin_router,
        timeslots_admin_router,
        bookings_admin_router,
    ]