import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BrandRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    slug: str


class ProductImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    url: str
    alt_text: str
    position: int


class ProductVariantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    size_ml: int
    price_paise: int
    sku: str
    stock: int


class ProductListItem(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    product_type: str
    brand: BrandRead
    fragrance_family: str
    gender: str
    concentration: str
    top_notes: str
    heart_notes: str
    base_notes: str
    starting_price_paise: int
    in_stock: bool
    image_url: str | None


class ProductDetail(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    product_type: str
    description: str
    brand: BrandRead
    fragrance_family: str
    gender: str
    concentration: str
    top_notes: str
    heart_notes: str
    base_notes: str
    variants: list[ProductVariantRead]
    images: list[ProductImageRead]
    created_at: datetime


class ProductListResponse(BaseModel):
    items: list[ProductListItem]
    total: int
    page: int
    page_size: int
