import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql.elements import ColumnElement

from app.models.catalog import Brand, Product, ProductVariant


class ProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    def _build_filter_conditions(
        self,
        search: str | None,
        brand_slug: str | None,
        product_type: str | None,
        fragrance_family: str | None,
        gender: str | None,
        min_price_paise: int | None,
        max_price_paise: int | None,
        in_stock_only: bool,
    ) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = [Product.is_active.is_(True)]
        if search:
            pattern = f"%{search.strip()}%"
            conditions.append(
                or_(
                    Product.name.ilike(pattern),
                    Brand.name.ilike(pattern),
                    Product.top_notes.ilike(pattern),
                    Product.heart_notes.ilike(pattern),
                    Product.base_notes.ilike(pattern),
                )
            )
        if brand_slug:
            conditions.append(Brand.slug == brand_slug)
        if product_type:
            conditions.append(
                func.lower(Product.product_type) == product_type.lower()
            )
        if fragrance_family:
            conditions.append(
                func.lower(Product.fragrance_family) == fragrance_family.lower()
            )
        if gender:
            conditions.append(func.lower(Product.gender) == gender.lower())
        starting_price_expression = (
            select(func.min(ProductVariant.price_paise))
            .where(ProductVariant.product_id == Product.id)
            .correlate(Product)
            .scalar_subquery()
        )
        if min_price_paise is not None:
            conditions.append(starting_price_expression >= min_price_paise)
        if max_price_paise is not None:
            conditions.append(starting_price_expression <= max_price_paise)
        if in_stock_only:
            conditions.append(Product.variants.any(ProductVariant.stock > 0))
        return conditions

    async def list_products(
        self,
        *,
        search: str | None,
        brand_slug: str | None,
        product_type: str | None,
        fragrance_family: str | None,
        gender: str | None,
        min_price_paise: int | None,
        max_price_paise: int | None,
        in_stock_only: bool,
        sort_by: str,
        page: int,
        page_size: int,
    ) -> tuple[list[Product], int]:
        conditions = self._build_filter_conditions(
            search=search,
            brand_slug=brand_slug,
            product_type=product_type,
            fragrance_family=fragrance_family,
            gender=gender,
            min_price_paise=min_price_paise,
            max_price_paise=max_price_paise,
            in_stock_only=in_stock_only,
        )
        count_statement = (
            select(func.count(Product.id))
            .join(Brand, Product.brand_id == Brand.id)
            .where(*conditions)
        )
        total = (await self.session.execute(count_statement)).scalar_one()

        starting_price_expression = (
            select(func.min(ProductVariant.price_paise))
            .where(ProductVariant.product_id == Product.id)
            .correlate(Product)
            .scalar_subquery()
        )
        if sort_by == "price_asc":
            order_by_clause = starting_price_expression.asc()
        elif sort_by == "price_desc":
            order_by_clause = starting_price_expression.desc()
        elif sort_by == "name_asc":
            order_by_clause = Product.name.asc()
        else:
            order_by_clause = Product.created_at.desc()

        list_statement = (
            select(Product)
            .join(Brand, Product.brand_id == Brand.id)
            .where(*conditions)
            .options(
                selectinload(Product.brand),
                selectinload(Product.variants),
                selectinload(Product.images),
            )
            .order_by(order_by_clause, Product.id.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        products = list((await self.session.execute(list_statement)).scalars().all())
        return products, total

    async def get_by_slug(self, slug: str) -> Product | None:
        statement = (
            select(Product)
            .where(Product.slug == slug, Product.is_active.is_(True))
            .options(
                selectinload(Product.brand),
                selectinload(Product.variants),
                selectinload(Product.images),
            )
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_variants_by_ids(
        self, variant_ids: list[uuid.UUID]
    ) -> list[ProductVariant]:
        if not variant_ids:
            return []
        statement = (
            select(ProductVariant)
            .where(ProductVariant.id.in_(variant_ids))
            .options(
                selectinload(ProductVariant.product).selectinload(Product.brand)
            )
        )
        result = await self.session.execute(statement)
        return list(result.scalars().all())