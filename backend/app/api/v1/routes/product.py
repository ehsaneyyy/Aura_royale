from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import SessionDependency
from app.schemas.product import ProductDetail, ProductListResponse
from app.services.product_service import ProductNotFoundError, ProductService

product_router = APIRouter(prefix="/product", tags=["product"])


@product_router.get("", response_model=ProductListResponse)
async def list_products(
    session: SessionDependency,
    search: Annotated[str | None, Query(max_length=120)] = None,
    brand: Annotated[str | None, Query(description="Brand slug")] = None,
    product_type: Annotated[
        str | None,
        Query(alias="type", description="car-perfume, attar-oil, or body-spray"),
    ] = None,
    family: Annotated[str | None, Query(description="Fragrance family")] = None,
    gender: Annotated[str | None, Query(description="men, women, or unisex")] = None,
    min_price_paise: Annotated[int | None, Query(ge=0)] = None,
    max_price_paise: Annotated[int | None, Query(ge=0)] = None,
    in_stock_only: bool = False,
    sort: Annotated[
        str, Query(description="newest, price_asc, price_desc, name_asc")
    ] = "newest",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 12,
) -> ProductListResponse:
    return await ProductService(session).list_products(
        search=search,
        brand_slug=brand,
        product_type=product_type,
        fragrance_family=family,
        gender=gender,
        min_price_paise=min_price_paise,
        max_price_paise=max_price_paise,
        in_stock_only=in_stock_only,
        sort_by=sort,
        page=page,
        page_size=page_size,
    )


@product_router.get("/{slug}", response_model=ProductDetail)
async def get_product(slug: str, session: SessionDependency) -> ProductDetail:
    try:
        return await ProductService(session).get_product_by_slug(slug)
    except ProductNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from None
