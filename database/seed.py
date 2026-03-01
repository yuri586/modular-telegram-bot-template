# database/seed.py
from __future__ import annotations

import asyncio

from config import settings
from database.engine import session_maker
from profiles.registry import get_profile


async def seed() -> None:
    profile = get_profile(settings.DEMO_PROFILE)
    async with session_maker() as session:
        await profile.seed(session)
    print(f"✔ Seeded demo profile: {profile.slug}")


if __name__ == "__main__":
    asyncio.run(seed())