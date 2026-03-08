from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import settings
from database.models import Base

engine = create_async_engine(settings.DB_URL, echo=settings.DB_ECHO)

session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def create_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def ensure_schema_compat() -> None:
    """
    Лёгкая совместимость схемы для dev-режима без Alembic.
    Сейчас поддерживаем добавление bookings.slot_id в существующей SQLite БД.
    """
    if engine.dialect.name != "sqlite":
        return

    async with engine.begin() as conn:
        result = await conn.execute(text("PRAGMA table_info(bookings)"))
        columns = {str(row[1]) for row in result.fetchall()}

        if "slot_id" not in columns:
            await conn.execute(text("ALTER TABLE bookings ADD COLUMN slot_id INTEGER"))

        await conn.execute(text("CREATE INDEX IF NOT EXISTS ix_bookings_slot_id ON bookings(slot_id)"))

async def close_engine() -> None:
    await engine.dispose()