# database/seed.py
from __future__ import annotations

import asyncio
from datetime import date, time, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from profiles.photographer.content import (
    PHOTOGRAPHER_BANNERS,
    PHOTOGRAPHER_ITEMS,
    PHOTOGRAPHER_SECTIONS,
    PHOTOGRAPHER_SERVICES,
    PHOTOGRAPHER_SLOT_DAYS_AHEAD,
    PHOTOGRAPHER_SLOT_TIMES,
)
from database.engine import session_maker
from database.models import Banner, ContentItem, Section, Service, TimeSlot


async def _upsert_banner(
    session: AsyncSession,
    *,
    name: str,
    description: str,
    photo: str | None,
) -> Banner:
    res = await session.execute(select(Banner).where(Banner.name == name))
    obj = res.scalar_one_or_none()
    if obj is None:
        obj = Banner(name=name, description=description, photo=photo)
        session.add(obj)
        await session.flush()
        return obj

    obj.description = description
    obj.photo = photo
    return obj


async def _upsert_section(
    session: AsyncSession,
    *,
    title: str,
    description: str | None,
    photo: str | None,
) -> Section:
    res = await session.execute(select(Section).where(Section.title == title))
    obj = res.scalars().first()
    if obj is None:
        obj = Section(title=title, description=description, photo=photo)
        session.add(obj)
        await session.flush()
        return obj

    obj.description = description
    obj.photo = photo
    return obj


async def _upsert_item(
    session: AsyncSession,
    *,
    section_id: int,
    title: str,
    body: str | None,
    photo: str | None,
    sort_order: int,
) -> ContentItem:
    res = await session.execute(
        select(ContentItem).where(
            ContentItem.section_id == section_id,
            ContentItem.title == title,
        )
    )
    obj = res.scalars().first()
    if obj is None:
        obj = ContentItem(
            section_id=section_id,
            title=title,
            body=body,
            photo=photo,
            sort_order=sort_order,
            is_active=True,
        )
        session.add(obj)
        await session.flush()
        return obj

    obj.body = body
    obj.photo = photo
    obj.sort_order = sort_order
    obj.is_active = True
    return obj


async def _upsert_service(
    session: AsyncSession,
    *,
    title: str,
    description: str | None,
    price: Decimal | None,
) -> Service:
    res = await session.execute(select(Service).where(Service.title == title))
    obj = res.scalars().first()
    if obj is None:
        obj = Service(title=title, description=description, price=price, is_active=True)
        session.add(obj)
        await session.flush()
        return obj

    obj.description = description
    obj.price = price
    obj.is_active = True
    return obj


async def _upsert_timeslot(
    session: AsyncSession,
    *,
    service_id: int,
    day: date,
    start_time: time,
) -> TimeSlot:
    res = await session.execute(
        select(TimeSlot).where(
            TimeSlot.service_id == service_id,
            TimeSlot.day == day,
            TimeSlot.start_time == start_time,
        )
    )
    obj = res.scalars().first()
    if obj is None:
        obj = TimeSlot(
            service_id=service_id,
            day=day,
            start_time=start_time,
            is_active=True,
            is_booked=False,
        )
        session.add(obj)
        await session.flush()
        return obj

    obj.is_active = True
    return obj


def _parse_hhmm(value: str) -> time:
    hour_s, minute_s = value.split(":")
    return time(hour=int(hour_s), minute=int(minute_s))


async def seed_photographer_demo(session: AsyncSession) -> None:
    for name, payload in PHOTOGRAPHER_BANNERS.items():
        await _upsert_banner(
            session,
            name=name,
            description=str(payload.get("description") or ""),
            photo=(str(payload["photo"]) if payload.get("photo") else None),
        )

    sections_by_title: dict[str, Section] = {}
    for raw_section in PHOTOGRAPHER_SECTIONS:
        title = str(raw_section["title"])
        section = await _upsert_section(
            session,
            title=title,
            description=(str(raw_section["description"]) if raw_section.get("description") else None),
            photo=(str(raw_section["photo"]) if raw_section.get("photo") else None),
        )
        sections_by_title[title] = section

    for section_title, items in PHOTOGRAPHER_ITEMS.items():
        section = sections_by_title.get(section_title)
        if section is None:
            continue

        for raw_item in items:
            await _upsert_item(
                session,
                section_id=section.id,
                title=str(raw_item["title"]),
                body=(str(raw_item["body"]) if raw_item.get("body") else None),
                photo=(str(raw_item["photo"]) if raw_item.get("photo") else None),
                sort_order=int(raw_item.get("sort_order", 0) or 0),
            )

    services: list[Service] = []
    for raw_service in PHOTOGRAPHER_SERVICES:
        price_raw = raw_service.get("price")
        price = Decimal(str(price_raw)) if price_raw else None
        service = await _upsert_service(
            session,
            title=str(raw_service["title"]),
            description=(str(raw_service["description"]) if raw_service.get("description") else None),
            price=price,
        )
        services.append(service)

    slot_times = [_parse_hhmm(value) for value in PHOTOGRAPHER_SLOT_TIMES]
    today = date.today()
    for service in services:
        for offset in range(PHOTOGRAPHER_SLOT_DAYS_AHEAD):
            day = today + timedelta(days=offset)
            if day.weekday() == 0:
                continue
            for slot_time in slot_times:
                await _upsert_timeslot(
                    session,
                    service_id=service.id,
                    day=day,
                    start_time=slot_time,
                )

    await session.commit()


async def seed() -> None:
    async with session_maker() as session:
        await seed_photographer_demo(session)
        print("✔ Photographer demo data seeded")


if __name__ == "__main__":
    asyncio.run(seed())
