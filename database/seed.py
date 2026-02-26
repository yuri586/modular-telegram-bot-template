# database/seed.py
from __future__ import annotations

import asyncio

from database.engine import session_maker
from database.orm_query import orm_seed_banners, orm_add_section
from common.texts_for_db import CORE_BANNERS, DEMO_CATEGORIES


async def seed() -> None:
    async with session_maker() as session:
        await orm_seed_banners(session, CORE_BANNERS)

        for title in DEMO_CATEGORIES:
            await orm_add_section(session, title=title)

        print("✔ CORE_BANNERS + DEMO_SECTIONS seeded")


if __name__ == "__main__":
    asyncio.run(seed())