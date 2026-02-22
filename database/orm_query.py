from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from database.models import Product


async def orm_add_product(
    session: AsyncSession,
    title: str,
    description: str | None,
    price: str | int | float | Decimal,
    photo: str | None,
) -> Product:

    price_dec = Decimal(str(price)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    obj = Product(
        title=title,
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


async def orm_get_products(session: AsyncSession):
    query = select(Product)
    result = await session.execute(query)
    return result.scalars().all()

async def orm_get_product(session: AsyncSession, product_id: int):
    query = select(Product).where(Product.id == product_id)
    result = await session.execute(query)
    return result.scalar()

async def orm_update_product(session: AsyncSession, product_id: int, data: dict) -> None:
    title = data.get("title")
    description = data.get("description")
    price = data.get("price")
    photo = data.get("photo")

    price_dec = Decimal(str(price)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    query = (
        update(Product)
        .where(Product.id == product_id)
        .values(
            title=title,
            description=description,
            price=price_dec,
            photo=photo,
        )
    )
    await session.execute(query)
    await session.commit()

async def orm_delete_product(session: AsyncSession, product_id: int):
    query = delete(Product).where(Product.id == product_id)
    await session.execute(query)
    await session.commit()

