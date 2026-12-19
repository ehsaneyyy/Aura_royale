from sqlalchemy.ext.asyncio import AsyncSession

from app.models.catalog import Product
from app.repositories.product_repository import ProductRepository
from app.schemas.product import (
    BrandRead,
    ProductDetail,
    ProductImageRead,
    ProductListItem,
    ProductListResponse,
    ProductVariantRead,
)

ALLOWED_SORT_OPTIONS = {"newest", "price_asc", "price_desc", "name_asc"}


class ProductNotFoundError(Exception):
    pass


class ProductService:
    def __init__(self, session: AsyncSession) -> None:
        self.product_repository = ProductRepository(session)

    async def list_products(
        self,
        *,
        search: str | None = None,
        brand_slug: str | None = None,
        product_type: str | None = None,
        fragrance_family: str | None = None,
        gender: str | None = None,
        min_price_paise: int | None = None,
        max_price_paise: int | None = None,
        in_stock_only: bool = False,
        sort_by: str = "newest",
        page: int = 1,
        page_size: int = 12,
    ) -> ProductListResponse:
        resolved_sort = sort_by if sort_by in ALLOWED_SORT_OPTIONS else "newest"
        products, total = await self.product_repository.list_products(
            search=search,
            brand_slug=brand_slug,
            product_type=product_type,
            fragrance_family=fragrance_family,
            gender=gender,
            min_price_paise=min_price_paise,
            max_price_paise=max_price_paise,
            in_stock_only=in_stock_only,
            sort_by=resolved_sort,
            page=page,
            page_size=page_size,
        )
        return ProductListResponse(
            items=[self._to_list_item(product) for product in products],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_product_by_slug(self, slug: str) -> ProductDetail:
        product = await self.product_repository.get_by_slug(slug)
        if product is None:
            raise ProductNotFoundError
        return self._to_detail(product)

    def _to_list_item(self, product: Product) -> ProductListItem:
        variants_by_price = sorted(
            product.variants, key=lambda variant: variant.price_paise
        )
        images_by_position = sorted(product.images, key=lambda image: image.position)
        return ProductListItem(
            id=product.id,
            name=product.name,
            slug=product.slug,
            product_type=product.product_type,
            brand=BrandRead.model_validate(product.brand),
            fragrance_family=product.fragrance_family,
            gender=product.gender,
            concentration=product.concentration,
            top_notes=product.top_notes,
            heart_notes=product.heart_notes,
            base_notes=product.base_notes,
            starting_price_paise=(
                variants_by_price[0].price_paise if variants_by_price else 0
            ),
            in_stock=any(variant.stock > 0 for variant in variants_by_price),
            image_url=images_by_position[0].url if images_by_position else None,
        )

    def _to_detail(self, product: Product) -> ProductDetail:
        variants_by_size = sorted(product.variants, key=lambda variant: variant.size_ml)
        images_by_position = sorted(product.images, key=lambda image: image.position)
        return ProductDetail(
            id=product.id,
            name=product.name,
            slug=product.slug,
            product_type=product.product_type,
            description=product.description,
            brand=BrandRead.model_validate(product.brand),
            fragrance_family=product.fragrance_family,
            gender=product.gender,
            concentration=product.concentration,
            top_notes=product.top_notes,
            heart_notes=product.heart_notes,
            base_notes=product.base_notes,
            variants=[
                ProductVariantRead.model_validate(variant)
                for variant in variants_by_size
            ],
            images=[
                ProductImageRead.model_validate(image) for image in images_by_position
            ],
            created_at=product.created_at,
        )
