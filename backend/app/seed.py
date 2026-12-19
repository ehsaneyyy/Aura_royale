import asyncio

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
            "url": "https://placehold.co/800x1000/171310/d4af37?text=Velvet+Oud+Car+Perfume",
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
            "url": "https://placehold.co/800x1000/14110f/d9a55b?text=Midnight+Amber+Car+Perfume",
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
            "url": "https://placehold.co/800x1000/1a2418/e8e0a8?text=Citrus+Aria+Car+Perfume",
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
            "url": "https://placehold.co/800x1000/101d26/bfe3f2?text=Aqua+Vetiver+Car+Perfume",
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
            "url": "https://placehold.co/800x1000/232028/f1ede4?text=White+Musk+Bloom+Car+Perfume",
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
            "url": "https://placehold.co/800x1000/241a12/e0b060?text=Velvet+Oud+Attar+Oil",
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
            "url": "https://placehold.co/800x1000/2b2a33/f0e6d2?text=White+Musk+Attar+Oil",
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
            "url": "https://placehold.co/800x1000/0f2430/a9e3f5?text=Aqua+Vetiver+Body+Spray",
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
            "url": "https://placehold.co/800x1000/2a1420/f4c6d7?text=Rose+Elixir+Body+Spray",
            "alt_text": "Rose Elixir Body Spray bottle",
        },
    },
]


async def seed_catalog() -> None:
    async with async_session_factory() as session:
        existing_product = (
            await session.execute(select(Product).limit(1))
        ).scalar_one_or_none()
        if existing_product is not None:
            print("Catalog already contains products; skipping seed.")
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
