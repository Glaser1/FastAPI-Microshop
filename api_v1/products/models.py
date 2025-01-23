from datetime import datetime

from sqlalchemy import func, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api_v1.base import Base


class Product(Base):
    name: Mapped[str]
    description: Mapped[str]
    price: Mapped[int]
    # orders: Mapped[list["Order"]] = relationship(secondary="order_product_assiciation", back_populates="products")
    orders_details: Mapped[list["OrderProductAssociation"]] = relationship(back_populates="product")


class Order(Base):
    promocode: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), default=datetime.now)
    # products: Mapped[list["Product"]] = relationship(secondary="order_product_assiciation", back_populates="orders")
    products_details: Mapped[list["OrderProductAssociation"]] = relationship(back_populates="order")


class OrderProductAssociation(Base):
    __tablename__ = "order_product_assiciation"
    __table_args__ = (UniqueConstraint("order_id", "product_id", name="idx_unique_order_product"),)

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    count: Mapped[int] = mapped_column(default=1, server_default="1")
    order: Mapped["Order"] = relationship(back_populates="products_details")
    product: Mapped["Product"] = relationship(back_populates="orders_details")
    unit_price: Mapped[int] = mapped_column(default=0, server_default="0")
