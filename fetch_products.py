import asyncio
from sqlalchemy import select
from api.database import async_session
from api.models import Store, Product, PriceHistory
from scraper.stores import UzumScraper, AsaxiyScraper

async def fetch():
    print("Fetching products from stores...")

    scrapers = [
        ("uzum", UzumScraper()),
        ("asaxiy", AsaxiyScraper()),
    ]

    queries = ["iphone", "samsung", "xiaomi", "laptop", "televizor"]

    async with async_session() as db:
        for store_slug, scraper in scrapers:
            store_result = await db.execute(select(Store).where(Store.slug == store_slug))
            store = store_result.scalar_one_or_none()

            if not store:
                print(f"Store {store_slug} not found")
                continue

            print(f"\nFetching from {store.name}...")

            for query in queries:
                try:
                    products = await scraper.search(query, limit=10)
                    print(f"  {query}: found {len(products)} products")

                    for p in products:
                        existing = await db.execute(
                            select(Product).where(
                                Product.store_id == store.id,
                                Product.external_id == p.external_id
                            )
                        )

                        if existing.scalar_one_or_none():
                            continue

                        product = Product(
                            store_id=store.id,
                            external_id=p.external_id,
                            name=p.name,
                            slug=p.slug,
                            category=p.category,
                            brand=p.brand,
                            image_url=p.image_url,
                            product_url=p.product_url,
                            current_price=p.current_price,
                            original_price=p.original_price,
                            rating=p.rating,
                            review_count=p.review_count,
                            in_stock=p.in_stock,
                        )
                        db.add(product)

                except Exception as e:
                    print(f"  {query}: error - {e}")

            await scraper.close()

        await db.commit()

        count = await db.execute(select(Product))
        products = count.scalars().all()
        print(f"\nTotal products in database: {len(products)}")

if __name__ == "__main__":
    asyncio.run(fetch())
