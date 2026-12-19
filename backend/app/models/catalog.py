import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime
from sqlmodel import Field, Relationship, SQLModel


class Brand(SQLModel, table=True):
    __tablename__ = "brand"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(unique=True, index=True, max_length=120)
    slug: str = Field(unique=True, index=True, max_length=140)
    description: str | None = Field(default=None)
    products: list["Product"] = Relationship(back_populates="brand")


class Product(SQLModel, table=True):
    __tablename__ = "product"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(index=True, max_length=160)
    slug: str = Field(unique=True, index=True, max_length=180)
    product_type: str = Field(default="car-perfume", index=True, max_length=40)
    description: str
    fragrance_family: str = Field(index=True, max_length=80)
    gender: str = Field(default="unisex", index=True, max_length=20)
    concentration: str = Field(default="Car Fragrance", max_length=20)
    top_notes: str = Field(default="")
    heart_notes: str = Field(default="")
    base_notes: str = Field(default="")
    is_active: bool = Field(default=True, index=True)
    brand_id: uuid.UUID = Field(foreign_key="brand.id", index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_type=DateTime(timezone=True),
        nullable=False,
    )

    brand: "Brand" = Relationship(back_populates="products")
    variants: list["ProductVariant"] = Relationship(
        back_populates="product", cascade_delete=True
    )
    images: list["ProductImage"] = Relationship(
        back_populates="product", cascade_delete=True
    )


class ProductVariant(SQLModel, table=True):
    __tablename__ = "product_variant"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    product_id: uuid.UUID = Field(foreign_key="product.id", index=True)
    size_ml: int
    price_paise: int
    sku: str = Field(unique=True, index=True, max_length=64)
    stock: int = Field(default=0, ge=0)

    product: "Product" = Relationship(back_populates="variants")


class ProductImage(SQLModel, table=True):
    __tablename__ = "product_image"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    product_id: uuid.UUID = Field(foreign_key="product.id", index=True)
    url: str
    alt_text: str = Field(default="", max_length=255)
    position: int = Field(default=0)

    product: "Product" = Relationship(back_populates="images")
