import asyncio

from sqlmodel import select

from app.core.database import async_session_factory, engine
from app.models.catalog import Brand, Product, ProductImage, ProductVariant

SEED_BRANDS = [
    {
        "name": "Aura Royale",
        "slug": "aura-royale",
        "description": "Our in-house collection of modern signature scents.",
    },
    {
        "name": "Maison Sillage",
        "slug": "maison-sillage",
        "description": "Elegant French-inspired compositions with a contemporary edge.",
    },
    {
        "name": "Oud Atelier",
        "slug": "oud-atelier",
        "description": "Rich oriental blends built around rare oud and resins.",
    },
]

SEED_PRODUCTS = [
    {
        "name": "Velvet Oud",
        "slug": "velvet-oud",
        "brand_slug": "oud-atelier",
        "description": "A deep, smoky oud wrapped in saffron and rose, finished with warm amber and vanilla.",
        "fragrance_family": "Woody Oriental",
        "gender": "unisex",
        "concentration": "EDP",
        "top_notes": "Saffron, Bergamot",
        "heart_notes": "Rose, Patchouli",
        "base_notes": "Oud, Amber, Vanilla",
        "variants": [
            {"size_ml": 50, "price_paise": 249900, "sku": "VELVET-OUD-50", "stock": 25},
            {
                "size_ml": 100,
                "price_paise": 399900,
                "sku": "VELVET-OUD-100",
                "stock": 15,
            },
        ],
        "images": [
            {
                "url": "https://placehold.co/800x1000/171310/d4af37?text=Velvet+Oud",
                "alt_text": "Velvet Oud perfume bottle",
            }
        ],
    },
    {
        "name": "Rose Elixir",
        "slug": "rose-elixir",
        "brand_slug": "maison-sillage",
        "description": "Juicy litchi and pink pepper open onto a lush damask rose heart, resting on soft white musk.",
        "fragrance_family": "Floral",
        "gender": "women",
        "concentration": "EDP",
        "top_notes": "Litchi, Pink Pepper",
        "heart_notes": "Damask Rose, Peony",
        "base_notes": "White Musk, Cedarwood",
        "variants": [
            {
                "size_ml": 30,
                "price_paise": 149900,
                "sku": "ROSE-ELIXIR-30",
                "stock": 30,
            },
            {
                "size_ml": 50,
                "price_paise": 219900,
                "sku": "ROSE-ELIXIR-50",
                "stock": 20,
            },
        ],
        "images": [
            {
                "url": "https://placehold.co/800x1000/2a1420/f4c6d7?text=Rose+Elixir",
                "alt_text": "Rose Elixir perfume bottle",
            }
        ],
    },
    {
        "name": "Citrus Aria",
        "slug": "citrus-aria",
        "brand_slug": "aura-royale",
        "description": "Sparkling Sicilian lemon and neroli over a crisp vetiver base, made for bright everyday wear.",
        "fragrance_family": "Citrus Aromatic",
        "gender": "unisex",
        "concentration": "EDT",
        "top_notes": "Sicilian Lemon, Bergamot",
        "heart_notes": "Neroli, Mint",
        "base_notes": "Vetiver, White Musk",
        "variants": [
            {
                "size_ml": 50,
                "price_paise": 129900,
                "sku": "CITRUS-ARIA-50",
                "stock": 40,
            },
            {
                "size_ml": 100,
                "price_paise": 199900,
                "sku": "CITRUS-ARIA-100",
                "stock": 30,
            },
        ],
        "images": [
            {
                "url": "https://placehold.co/800x1000/1a2418/e8e0a8?text=Citrus+Aria",
                "alt_text": "Citrus Aria perfume bottle",
            }
        ],
    },
    {
        "name": "Midnight Amber",
        "slug": "midnight-amber",
        "brand_slug": "oud-atelier",
        "description": "Black pepper and cardamom ignite a smoky heart of tobacco leaf, settling into amber and tonka.",
        "fragrance_family": "Amber Spicy",
        "gender": "men",
        "concentration": "Parfum",
        "top_notes": "Black Pepper, Cardamom",
        "heart_notes": "Cinnamon, Tobacco Leaf",
        "base_notes": "Amber, Labdanum, Tonka Bean",
        "variants": [
            {
                "size_ml": 50,
                "price_paise": 279900,
                "sku": "MIDNIGHT-AMBER-50",
                "stock": 18,
            },
            {
                "size_ml": 100,
                "price_paise": 449900,
                "sku": "MIDNIGHT-AMBER-100",
                "stock": 0,
            },
        ],
        "images": [
            {
                "url": "https://placehold.co/800x1000/14110f/d9a55b?text=Midnight+Amber",
                "alt_text": "Midnight Amber perfume bottle",
            }
        ],
    },
    {
        "name": "White Musk Bloom",
        "slug": "white-musk-bloom",
        "brand_slug": "aura-royale",
        "description": "Airy pear and freesia float over jasmine and creamy white musk for a clean, luminous finish.",
        "fragrance_family": "Musk Floral",
        "gender": "women",
        "concentration": "EDP",
        "top_notes": "Pear, Freesia",
        "heart_notes": "Jasmine, Lily of the Valley",
        "base_notes": "White Musk, Sandalwood",
        "variants": [
            {"size_ml": 50, "price_paise": 159900, "sku": "WHITE-MUSK-50", "stock": 35},
            {
                "size_ml": 100,
                "price_paise": 239900,
                "sku": "WHITE-MUSK-100",
                "stock": 22,
            },
        ],
        "images": [
            {
                "url": "https://placehold.co/800x1000/232028/f1ede4?text=White+Musk+Bloom",
                "alt_text": "White Musk Bloom perfume bottle",
            }
        ],
    },
    {
        "name": "Aqua Vetiver",
        "slug": "aqua-vetiver",
        "brand_slug": "maison-sillage",
        "description": "A bracing sea breeze with grapefruit and lavender, anchored by earthy vetiver and driftwood.",
        "fragrance_family": "Aquatic Woody",
        "gender": "men",
        "concentration": "EDT",
        "top_notes": "Sea Breeze, Grapefruit",
        "heart_notes": "Lavender, Geranium",
        "base_notes": "Vetiver, Driftwood",
        "variants": [
            {
                "size_ml": 50,
                "price_paise": 139900,
                "sku": "AQUA-VETIVER-50",
                "stock": 28,
            },
            {
                "size_ml": 100,
                "price_paise": 209900,
                "sku": "AQUA-VETIVER-100",
                "stock": 20,
            },
        ],
        "images": [
            {
                "url": "https://placehold.co/800x1000/101d26/bfe3f2?text=Aqua+Vetiver",
                "alt_text": "Aqua Vetiver perfume bottle",
            }
        ],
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
        brand_by_slug: dict[str, Brand] = {}
        for brand_entry in SEED_BRANDS:
            brand = Brand(**brand_entry)
            session.add(brand)
            brand_by_slug[brand.slug] = brand
        await session.flush()
        for product_entry in SEED_PRODUCTS:
            entry = dict(product_entry)
            variants_data = entry.pop("variants")
            images_data = entry.pop("images")
            brand_slug = entry.pop("brand_slug")
            product = Product(**entry, brand_id=brand_by_slug[brand_slug].id)
            session.add(product)
            await session.flush()
            for variant_data in variants_data:
                session.add(ProductVariant(product_id=product.id, **variant_data))
            for position, image_data in enumerate(images_data):
                session.add(
                    ProductImage(product_id=product.id, position=position, **image_data)
                )
        await session.commit()
    await engine.dispose()
    print("Seeded 3 brands and 6 products.")


if __name__ == "__main__":
    asyncio.run(seed_catalog())
