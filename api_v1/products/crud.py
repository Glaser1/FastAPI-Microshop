import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api_v1.products.models import Product, Order, OrderProductAssociation
from api_v1.products.schemas import ProductCreateOrUpdateSchema, ProductUpdatePartialSchema

from utils.db_helper import db_helper


async def get_products(session: AsyncSession) -> list[Product]:
    stmt = select(Product).order_by(Product.id)
    products = await session.scalars(stmt)
    return list(products.all())


async def get_product_by_id(session: AsyncSession, product_id: int) -> Product | None:
    return await session.get(Product, product_id)


# async def create_product(session: AsyncSession, product_in: ProductCreateOrUpdateSchema) -> Product:
#     product = Product(**product_in.model_dump())
#     session.add(product)
#     await session.commit()
#     return product


async def update_product(
    session: AsyncSession,
    product: Product,
    product_update: ProductCreateOrUpdateSchema | ProductUpdatePartialSchema,
    partial: bool = False,
):
    for name, value in product_update.model_dump(exclude_unset=partial).items():
        setattr(product, name, value)
    await session.commit()
    return product


async def delete_product(session: AsyncSession, product: Product) -> None:
    await session.delete(product)
    await session.commit()


async def create_order(session: AsyncSession, promocode: str | None = None) -> Order:
    order = Order(promocode=promocode)
    session.add(order)
    await session.commit()
    return order


async def create_product(session: AsyncSession, name: str, description: str, price: int) -> Product:
    product = Product(name=name, description=description, price=price)
    session.add(product)
    await session.commit()
    return product


async def get_orders_with_products(session: AsyncSession) -> list[Order]:
    stmt = select(Order).options(selectinload(Order.products)).order_by(Order.id)
    orders = await session.scalars(stmt)
    return list(orders)


async def create_orders_and_products(session: AsyncSession):
    order_one = await create_order(session)
    order_promo = await create_order(session, "promo")

    mouse = await create_product(session, "Mouse", "Greate gaming mouse", 123)
    keyboard = await create_product(session, "Keyboard", "Greate gaming keyboard", 149)
    display = await create_product(session, "Display", "Office display", 299)

    order_one = await session.get(
        Order,
        order_one.id,
        options=(selectinload(Order.products)),
    )
    order_promo = await session.get(
        Order,
        order_promo.id,
        options=(selectinload(Order.products)),
    )
    order_one.products.append(mouse)
    order_one.products.append(keyboard)
    order_promo.products = [keyboard, display]

    await session.commit()


async def demo_get_orders_with_products_through_secondary(session: AsyncSession):
    orders = await get_orders_with_products(session=session)
    for order in orders:
        print(order.id, order.promocode, order.created_at, "products:")
        for product in order.products:
            print("-", product.id, product.name)


async def get_orders_with_products_assoc(session: AsyncSession) -> list[Order]:
    stmt = (
        select(Order)
        .options(selectinload(Order.products_details).joinedload(OrderProductAssociation.product))
        .order_by(Order.id)
    )
    orders = await session.scalars(stmt)
    return list(orders)


async def demo_get_orders_with_products_with_assoc(session: AsyncSession):
    orders = await get_orders_with_products_assoc(session)

    for order in orders:
        print(order.id, order.promocode, order.created_at, "products:")
        for order_product_details in order.products_details:
            print(
                "-",
                order_product_details.product.id,
                order_product_details.product.name,
                "qty: ",
                order_product_details.count,
                order_product_details.product.price,
            )


async def create_gift_product_for_existing_orders(session: AsyncSession):
    orders = await get_orders_with_products_assoc(session)
    gift_product = await create_product(session, name="Gift", description="Gift for you", price=0)

    for order in orders:
        order.products_details.append(OrderProductAssociation(product=gift_product, count=1, unit_price=0))
    await session.commit()


async def demo_m2m(session: AsyncSession):
    # await create_gift_product_for_existing_orders(session=session)
    await demo_get_orders_with_products_with_assoc(session=session)


async def main():
    async with db_helper.session_factory() as session:
        await demo_m2m(session=session)


if __name__ == "__main__":
    asyncio.run(main())
