import asyncio

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.database import async_session_factory, engine
from app.models.catalog import Brand, Product, ProductImage, ProductVariant

SIZE_PRICES_PAISE = {50: 19900, 100: 35000, 150: 49900}
SIZE_STOCK = {50: 40, 100: 30, 150: 20}

SEED_BRAND = {
    "name": "Aura Royale",
    "slug": "aura-royale",
    "description": "Our in-house collection of car perfumes, attar oils, and body sprays.",
}

SEED_PRODUCTS = [
    {
        "name": "Velvet Oud Car Perfume",
        "slug": "velvet-oud-car-perfume",
        "product_type": "car-perfume",
        "description": "A deep, smoky oud wrapped in saffron and rose, crafted as a long-lasting car perfume with warm amber and vanilla.",
        "fragrance_family": "woody",
        "gender": "unisex",
        "concentration": "Car Fragrance",
        "top_notes": "Saffron, Bergamot",
        "heart_notes": "Rose, Patchouli",
        "base_notes": "Oud, Amber, Vanilla",
        "image": {
            "url": "/images/products/velvet-oud-car-perfume.jpg",
            "alt_text": "Velvet Oud Car Perfume bottle",
        },
    },
    {
        "name": "Midnight Amber Car Perfume",
        "slug": "midnight-amber-car-perfume",
        "product_type": "car-perfume",
        "description": "Black pepper and cardamom ignite a smoky heart of tobacco leaf, a bold car perfume settling into amber and tonka.",
        "fragrance_family": "amber",
        "gender": "men",
        "concentration": "Car Fragrance",
        "top_notes": "Black Pepper, Cardamom",
        "heart_notes": "Tobacco Leaf, Cinnamon",
        "base_notes": "Amber, Tonka Bean, Benzoin",
        "image": {
            "url": "/images/products/midnight-amber-car-perfume.jpg",
            "alt_text": "Midnight Amber Car Perfume bottle",
        },
    },
    {
        "name": "Citrus Aria Car Perfume",
        "slug": "citrus-aria-car-perfume",
        "product_type": "car-perfume",
        "description": "Sparkling Sicilian lemon and neroli over a crisp vetiver base, a bright everyday car perfume.",
        "fragrance_family": "citrus",
        "gender": "unisex",
        "concentration": "Car Fragrance",
        "top_notes": "Sicilian Lemon, Bergamot",
        "heart_notes": "Neroli, Mint",
        "base_notes": "Vetiver, White Musk",
        "image": {
            "url": "/images/products/citrus-aria-car-perfume.jpg",
            "alt_text": "Citrus Aria Car Perfume bottle",
        },
    },
    {
        "name": "Aqua Vetiver Car Perfume",
        "slug": "aqua-vetiver-car-perfume",
        "product_type": "car-perfume",
        "description": "A bracing sea breeze with grapefruit and lavender, a fresh car perfume anchored by earthy vetiver and driftwood.",
        "fragrance_family": "aquatic",
        "gender": "men",
        "concentration": "Car Fragrance",
        "top_notes": "Sea Breeze, Grapefruit",
        "heart_notes": "Lavender, Geranium",
        "base_notes": "Vetiver, Driftwood",
        "image": {
            "url": "/images/products/aqua-vetiver-car-perfume.jpg",
            "alt_text": "Aqua Vetiver Car Perfume bottle",
        },
    },
    {
        "name": "White Musk Bloom Car Perfume",
        "slug": "white-musk-bloom-car-perfume",
        "product_type": "car-perfume",
        "description": "Airy pear and freesia float over jasmine and creamy white musk, a clean, luminous car perfume.",
        "fragrance_family": "floral",
        "gender": "women",
        "concentration": "Car Fragrance",
        "top_notes": "Pear, Freesia",
        "heart_notes": "Jasmine, Lily of the Valley",
        "base_notes": "White Musk, Sandalwood",
        "image": {
            "url": "/images/products/white-musk-bloom-car-perfume.jpg",
            "alt_text": "White Musk Bloom Car Perfume bottle",
        },
    },
    {
        "name": "Velvet Oud Attar Oil",
        "slug": "velvet-oud-attar-oil",
        "product_type": "attar-oil",
        "description": "A concentrated, alcohol-free attar oil with smoky oud, saffron and rose resting on warm amber and vanilla.",
        "fragrance_family": "woody",
        "gender": "unisex",
        "concentration": "Attar Oil",
        "top_notes": "Saffron, Rose",
        "heart_notes": "Patchouli, Cedarwood",
        "base_notes": "Oud, Amber, Vanilla",
        "image": {
            "url": "/images/products/velvet-oud-attar-oil.jpg",
            "alt_text": "Velvet Oud Attar Oil bottle",
        },
    },
    {
        "name": "White Musk Attar Oil",
        "slug": "white-musk-attar-oil",
        "product_type": "attar-oil",
        "description": "A concentrated, alcohol-free attar oil blending pear and freesia with jasmine and creamy white musk.",
        "fragrance_family": "musk",
        "gender": "unisex",
        "concentration": "Attar Oil",
        "top_notes": "Pear, Freesia",
        "heart_notes": "Jasmine, Lily of the Valley",
        "base_notes": "White Musk, Sandalwood",
        "image": {
            "url": "/images/products/white-musk-attar-oil.jpg",
            "alt_text": "White Musk Attar Oil bottle",
        },
    },
    {
        "name": "Aqua Vetiver Body Spray",
        "slug": "aqua-vetiver-body-spray",
        "product_type": "body-spray",
        "description": "A refreshing body spray with sea breeze, grapefruit and lavender over earthy vetiver and driftwood.",
        "fragrance_family": "aquatic",
        "gender": "men",
        "concentration": "Body Spray",
        "top_notes": "Sea Breeze, Grapefruit",
        "heart_notes": "Lavender, Geranium",
        "base_notes": "Vetiver, Driftwood",
        "image": {
            "url": "/images/products/aqua-vetiver-body-spray.jpg",
            "alt_text": "Aqua Vetiver Body Spray bottle",
        },
    },
    {
        "name": "Rose Elixir Body Spray",
        "slug": "rose-elixir-body-spray",
        "product_type": "body-spray",
        "description": "A delicate body spray opening with litchi and pink pepper onto damask rose, peony and soft white musk.",
        "fragrance_family": "floral",
        "gender": "women",
        "concentration": "Body Spray",
        "top_notes": "Litchi, Pink Pepper",
        "heart_notes": "Damask Rose, Peony",
        "base_notes": "White Musk, Cedarwood",
        "image": {
            "url": "/images/products/rose-elixir-body-spray.jpg",
            "alt_text": "Rose Elixir Body Spray bottle",
        },
    },
]


async def backfill_product_images(session: AsyncSession) -> int:
    updated = 0
    for entry in SEED_PRODUCTS:
        product = (
            await session.execute(select(Product).where(Product.slug == entry["slug"]))
        ).scalar_one_or_none()
        if product is None:
            continue
        image_data = entry["image"]
        image = (
            (
                await session.execute(
                    select(ProductImage)
                    .where(ProductImage.product_id == product.id)
                    .order_by(ProductImage.position)
                )
            )
            .scalars()
            .first()
        )
        if image is None:
            session.add(
                ProductImage(
                    product_id=product.id,
                    position=0,
                    url=image_data["url"],
                    alt_text=image_data["alt_text"],
                )
            )
            updated += 1
        elif image.url != image_data["url"] or image.alt_text != image_data["alt_text"]:
            image.url = image_data["url"]
            image.alt_text = image_data["alt_text"]
            session.add(image)
            updated += 1
    return updated


async def seed_catalog() -> None:
    async with async_session_factory() as session:
        existing_product = (
            await session.execute(select(Product).limit(1))
        ).scalar_one_or_none()
        if existing_product is not None:
            updated = await backfill_product_images(session)
            if updated:
                await session.commit()
                print(f"Catalog already exists; refreshed {updated} product images.")
            else:
                print("Catalog already contains products; skipping seed.")
            await engine.dispose()
            return
        brand = Brand(**SEED_BRAND)
        session.add(brand)
        await session.flush()
        for entry in reversed(SEED_PRODUCTS):
            product_data = dict(entry)
            image_data = product_data.pop("image")
            product = Product(**product_data, brand_id=brand.id)
            session.add(product)
            await session.flush()
            for size, price_paise in SIZE_PRICES_PAISE.items():
                session.add(
                    ProductVariant(
                        product_id=product.id,
                        size_ml=size,
                        price_paise=price_paise,
                        sku=f"{product.slug.upper()}-{size}ML",
                        stock=SIZE_STOCK[size],
                    )
                )
            session.add(
                ProductImage(
                    product_id=product.id,
                    position=0,
                    url=image_data["url"],
                    alt_text=image_data["alt_text"],
                )
            )
        await session.commit()
    await engine.dispose()
    print(f"Seeded 1 brand and {len(SEED_PRODUCTS)} products.")


if __name__ == "__main__":
    asyncio.run(seed_catalog())
