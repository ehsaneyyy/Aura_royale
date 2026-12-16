import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime

from sqlmodel import Field, Relationship, SQLModel


class Order(SQLModel, table=True):
    __tablename__ = "customer_order"
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID | None = Field(
        default=None, foreign_key="customer.id", index=True
    )
    customer_name: str = Field(max_length=120)
    customer_email: str = Field(index=True, max_length=255)
    customer_phone: str = Field(max_length=20)
    shipping_address: str
    status: str = Field(default="pending", index=True, max_length=20)
    subtotal_paise: int
    shipping_paise: int = Field(default=0)
    total_paise: int
    razorpay_order_id: str | None = Field(default=None, unique=True, index=True)
    razorpay_payment_id: str | None = Field(default=None)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
        nullable=False,
    )
    items: list["OrderItem"] = Relationship(back_populates="order", cascade_delete=True)


class OrderItem(SQLModel, table=True):
    __tablename__ = "order_item"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    order_id: uuid.UUID = Field(foreign_key="customer_order.id", index=True)
    variant_id: uuid.UUID = Field(foreign_key="product_variant.id")
    product_name: str = Field(max_length=160)
    brand_name: str = Field(max_length=120)
    size_ml: int
    unit_price_paise: int
    quantity: int
    order: "Order" = Relationship(back_populates="items")
