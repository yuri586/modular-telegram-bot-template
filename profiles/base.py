from __future__ import annotations
from dataclasses import dataclass
from typing import Awaitable, Callable
from sqlalchemy.ext.asyncio import AsyncSession

SeedFn = Callable[[AsyncSession], Awaitable[None]]

@dataclass(frozen=True)
class DemoProfile:
    slug: str
    seed: SeedFn