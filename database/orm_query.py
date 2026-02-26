# database/orm_query.py
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import cast

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Banner, ContentItem, Product, Section, User
from utils.paginator import Page, paginate


# ----------------------------
# PRODUCTS (plugin / demo)
# ----------------------------

async def orm_add_product(
    session: AsyncSession,
    title: str,
    description: str | None,
    price: str | int | float | Decimal,
    photo: str | None,
) -> Product:
    price_dec = Decimal(str(price)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    obj = Product(
        title=title.strip(),
        description=description,
        price=price_dec,
        photo=photo,
    )
    session.add(obj)

    try:
        await session.commit()
    except Exception:
        await session.rollback()
        raise

    await session.refresh(obj)
    return obj


async def orm_get_products(session: AsyncSession) -> list[Product]:
    result = await session.execute(select(Product).order_by(Product.id.desc()))
    return cast(list[Product], result.scalars().all())


async def orm_get_product(session: AsyncSession, product_id: int) -> Product | None:
    result = await session.execute(select(Product).where(Product.id == product_id))
    return result.scalar_one_or_none()


async def orm_update_product(session: AsyncSession, product_id: int, data: dict) -> None:
    title = data.get("title")
    description = data.get("description")
    photo = data.get("photo")

    price = data.get("price")
    if price is None:
        raise ValueError("price is required")

    price_dec = Decimal(str(price)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    await session.execute(
        update(Product)
        .where(Product.id == product_id)
        .values(
            title=title.strip() if isinstance(title, str) else title,
            description=description,
            price=price_dec,
            photo=photo,
        )
    )
    await session.commit()


async def orm_delete_product(session: AsyncSession, product_id: int) -> None:
    await session.execute(delete(Product).where(Product.id == product_id))
    await session.commit()


async def orm_get_products_page(
    session: AsyncSession,
    *,
    page: int = 1,
    per_page: int = 6,
) -> Page[Product]:
    stmt = select(Product).order_by(Product.id.desc())
    return await paginate(session, stmt, page=page, per_page=per_page)


# ----------------------------
# BANNERS (L0 info pages)
# ----------------------------

async def orm_seed_banners(session: AsyncSession, pages: dict[str, str]) -> None:
    result = await session.execute(select(Banner.name))
    existing = set(result.scalars().all())

    for name, desc in pages.items():
        if name not in existing:
            session.add(Banner(name=name, description=desc, photo=None))

    await session.commit()


async def orm_get_banner(session: AsyncSession, name: str) -> Banner | None:
    result = await session.execute(select(Banner).where(Banner.name == name))
    return result.scalar_one_or_none()


async def orm_set_banner_photo(session: AsyncSession, name: str, photo: str) -> None:
    await session.execute(update(Banner).where(Banner.name == name).values(photo=photo))
    await session.commit()


async def orm_set_banner_description(session: AsyncSession, name: str, description: str) -> None:
    await session.execute(
        update(Banner).where(Banner.name == name).values(description=description)
    )
    await session.commit()


# ----------------------------
# USERS (core)
# ----------------------------

async def orm_get_or_create_user(
    session: AsyncSession,
    *,
    tg_id: int,
    first_name: str | None = None,
    last_name: str | None = None,
) -> User:
    result = await session.execute(select(User).where(User.tg_id == tg_id))
    user = result.scalar_one_or_none()

    if user:
        changed = False
        if first_name is not None and user.first_name != first_name:
            user.first_name = first_name
            changed = True
        if last_name is not None and user.last_name != last_name:
            user.last_name = last_name
            changed = True

        if changed:
            await session.commit()
            await session.refresh(user)

        return user

    user = User(tg_id=tg_id, first_name=first_name, last_name=last_name)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def orm_set_user_phone(session: AsyncSession, *, tg_id: int, phone: str) -> None:
    phone = phone.strip()
    if not phone:
        return
    await session.execute(update(User).where(User.tg_id == tg_id).values(phone=phone))
    await session.commit()


# ----------------------------
# SECTIONS (L1)
# ----------------------------

async def orm_get_sections(session: AsyncSession) -> list[Section]:
    result = await session.execute(select(Section).order_by(Section.id.asc()))
    return list(result.scalars().all())


async def orm_get_section(session: AsyncSession, section_id: int) -> Section | None:
    result = await session.execute(select(Section).where(Section.id == section_id))
    return result.scalar_one_or_none()


async def orm_add_section(
    session: AsyncSession,
    title: str,
    description: str | None = None,
    photo: str | None = None,
) -> Section:
    obj = Section(title=title.strip(), description=description, photo=photo)
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj


# ----------------------------
# CONTENT ITEMS (L2/L3)
# ----------------------------

async def orm_get_items_page(
    session: AsyncSession,
    *,
    section_id: int,
    page: int = 1,
    per_page: int = 6,
    mode: int = 0,  # 0=active, 1=hidden, 2=all
) -> Page[ContentItem]:
    stmt = select(ContentItem).where(ContentItem.section_id == section_id)

    if mode == 0:
        stmt = stmt.where(ContentItem.is_active == True)   # noqa: E712
    elif mode == 1:
        stmt = stmt.where(ContentItem.is_active == False)  # noqa: E712
    else:
        # mode == 2 -> all, без фильтра
        pass

    stmt = stmt.order_by(ContentItem.sort_order.asc(), ContentItem.id.asc())
    return await paginate(session, stmt, page=page, per_page=per_page)


async def orm_get_item(session: AsyncSession, item_id: int) -> ContentItem | None:
    result = await session.execute(select(ContentItem).where(ContentItem.id == item_id))
    return result.scalar_one_or_none()


async def orm_add_item(
    session: AsyncSession,
    *,
    section_id: int,
    title: str,
    body: str | None = None,
    photo: str | None = None,
    sort_order: int = 0,
) -> ContentItem:
    obj = ContentItem(
        section_id=section_id,
        title=title.strip(),
        body=body,
        photo=photo,
        sort_order=sort_order,
        is_active=True,
    )
    session.add(obj)
    await session.commit()
    await session.refresh(obj)
    return obj


async def orm_update_item(
    session: AsyncSession,
    item_id: int,
    *,
    title: str | None = None,
    body: str | None = None,
    photo: str | None = None,
    sort_order: int | None = None,
    is_active: bool | None = None,
) -> None:
    values: dict = {}
    if title is not None:
        values["title"] = title.strip()
    if body is not None:
        values["body"] = body
    if photo is not None:
        values["photo"] = photo
    if sort_order is not None:
        values["sort_order"] = sort_order
    if is_active is not None:
        values["is_active"] = is_active

    if not values:
        return

    await session.execute(update(ContentItem).where(ContentItem.id == item_id).values(**values))
    await session.commit()


async def orm_delete_item(session: AsyncSession, item_id: int) -> None:
    await session.execute(delete(ContentItem).where(ContentItem.id == item_id))
    await session.commit()



async def orm_toggle_item_active(session: AsyncSession, item_id: int) -> None:
    item = await orm_get_item(session, item_id)
    if not item:
        return
    item.is_active = not item.is_active
    await session.commit()