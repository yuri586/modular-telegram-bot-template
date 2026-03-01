from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from database.seed import seed_photographer_demo

async def seed(session: AsyncSession) -> None:
    await seed_photographer_demo(session)