# database/models.py
from __future__ import annotations

from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    __abstract__ = True

    created: Mapped[DateTime] = mapped_column(DateTime, default=func.now())
    updated: Mapped[DateTime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())


# ----------------------------
# CORE: banners (L0 pages)
# ----------------------------
class Banner(Base):
    __tablename__ = "banners"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo: Mapped[str | None] = mapped_column(String(255), nullable=True)


# ----------------------------
# CORE: users
# ----------------------------
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    first_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)


# ----------------------------
# CORE: sections (L1)
# ----------------------------
class Section(Base):
    __tablename__ = "sections"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # связь: один Section -> много ContentItem
    items: Mapped[list["ContentItem"]] = relationship(
        back_populates="section",
        cascade="all, delete-orphan",
        order_by="ContentItem.sort_order",
    )


# ----------------------------
# CORE: content items (L2 list + L3 card)
# ----------------------------
class ContentItem(Base):
    """
    Универсальная сущность “контент”.
    Примеры:
    - пост/страница автора
    - работа художника (картинка + описание)
    - услуга (текст + фото)
    - статья/глава/карточка и т.д.
    """
    __tablename__ = "content_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    section_id: Mapped[int] = mapped_column(
        ForeignKey("sections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # для ручной сортировки внутри раздела
    sort_order: Mapped[int] = mapped_column(default=0)

    # опционально: “скрыть, но не удалить”
    is_active: Mapped[bool] = mapped_column(default=True)

    section: Mapped["Section"] = relationship(back_populates="items")


# ----------------------------
# PLUGIN/DEMO: products (оставляем как плагин)
# ----------------------------
class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    photo: Mapped[str | None] = mapped_column(String(150), nullable=True)