from __future__ import annotations

from datetime import date, time, timedelta

from database.orm_query import (
    orm_add_service,
    orm_add_timeslot,
    orm_admin_set_booking_status,
    orm_cancel_user_booking,
    orm_create_booking_for_slot,
    orm_get_timeslot,
    orm_get_user_booking,
)


async def _make_service_with_slot(session):
    service = await orm_add_service(session, title="Тестовая услуга", description=None, price=None)
    slot = await orm_add_timeslot(
        session,
        service_id=service.id,
        day=date.today() + timedelta(days=1),
        start_time=time(10, 30),
    )
    return service, slot


async def test_create_booking_marks_slot_booked(session):
    _, slot = await _make_service_with_slot(session)

    booking = await orm_create_booking_for_slot(session, tg_id=1001, slot_id=slot.id)
    assert booking is not None
    assert booking.slot_id == slot.id
    assert booking.status == "new"

    slot_after = await orm_get_timeslot(session, slot.id)
    assert slot_after is not None
    assert slot_after.is_booked is True


async def test_cannot_double_book_same_slot(session):
    _, slot = await _make_service_with_slot(session)

    first = await orm_create_booking_for_slot(session, tg_id=1001, slot_id=slot.id)
    second = await orm_create_booking_for_slot(session, tg_id=1002, slot_id=slot.id)

    assert first is not None
    assert second is None


async def test_user_cancel_releases_slot_and_updates_status(session):
    _, slot = await _make_service_with_slot(session)
    booking = await orm_create_booking_for_slot(session, tg_id=2001, slot_id=slot.id)
    assert booking is not None

    cancelled = await orm_cancel_user_booking(session, booking_id=booking.id, tg_id=2001)
    assert cancelled is True

    booking_after = await orm_get_user_booking(session, booking_id=booking.id, tg_id=2001)
    assert booking_after is not None
    assert booking_after.status == "cancelled_by_user"

    slot_after = await orm_get_timeslot(session, slot.id)
    assert slot_after is not None
    assert slot_after.is_booked is False


async def test_admin_status_changes_and_releases_slot_on_cancel(session):
    _, slot = await _make_service_with_slot(session)
    booking = await orm_create_booking_for_slot(session, tg_id=3001, slot_id=slot.id)
    assert booking is not None

    ok, reason, confirmed = await orm_admin_set_booking_status(
        session,
        booking_id=booking.id,
        target_status="confirmed",
    )
    assert ok is True
    assert reason == "updated"
    assert confirmed is not None
    assert confirmed.status == "confirmed"

    ok, reason, cancelled = await orm_admin_set_booking_status(
        session,
        booking_id=booking.id,
        target_status="cancelled_by_admin",
    )
    assert ok is True
    assert reason == "updated"
    assert cancelled is not None
    assert cancelled.status == "cancelled_by_admin"

    slot_after = await orm_get_timeslot(session, slot.id)
    assert slot_after is not None
    assert slot_after.is_booked is False
