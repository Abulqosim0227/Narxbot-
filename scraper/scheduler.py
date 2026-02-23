import asyncio
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.database import async_session
from api.models import Store, Product, PriceHistory
from scraper.stores import UzumScraper, AsaxiyScraper, MediaparkScraper, TexnomartScraper, BookuzScraper
from scraper.categories import PRIORITY_QUERIES


SCRAPERS = {
    "uzum": UzumScraper,
    "asaxiy": AsaxiyScraper,
    "mediapark": MediaparkScraper,
    "texnomart": TexnomartScraper,
    "bookuz": BookuzScraper,
}


async def sync_store(store_slug: str, db: AsyncSession):
    scraper_class = SCRAPERS.get(store_slug)
    if not scraper_class:
        return

    scraper = scraper_class()

    try:
        query = select(Store).where(Store.slug == store_slug)
        result = await db.execute(query)
        store = result.scalar_one_or_none()

        if not store:
            store = Store(
                name=scraper.store_name,
                slug=scraper.store_slug,
                base_url=scraper.base_url,
                api_url=scraper.api_url,
            )
            db.add(store)
            await db.flush()

        for query_text in PRIORITY_QUERIES:
            products = await scraper.search(query_text, limit=50)

            for scraped in products:
                existing = await db.execute(
                    select(Product).where(
                        Product.store_id == store.id,
                        Product.external_id == scraped.external_id,
                    )
                )
                product = existing.scalar_one_or_none()

                if product:
                    if product.current_price != scraped.current_price:
                        history = PriceHistory(
                            product_id=product.id,
                            price=scraped.current_price,
                            original_price=scraped.original_price,
                        )
                        db.add(history)

                    product.name = scraped.name
                    product.current_price = scraped.current_price
                    product.original_price = scraped.original_price
                    product.image_url = scraped.image_url
                    product.rating = scraped.rating
                    product.review_count = scraped.review_count
                    product.in_stock = scraped.in_stock
                    product.updated_at = datetime.utcnow()
                else:
                    product = Product(
                        store_id=store.id,
                        external_id=scraped.external_id,
                        name=scraped.name,
                        slug=scraped.slug,
                        description=scraped.description,
                        category=scraped.category,
                        brand=scraped.brand,
                        image_url=scraped.image_url,
                        product_url=scraped.product_url,
                        current_price=scraped.current_price,
                        original_price=scraped.original_price,
                        rating=scraped.rating,
                        review_count=scraped.review_count,
                        in_stock=scraped.in_stock,
                    )
                    db.add(product)

                    history = PriceHistory(
                        product_id=product.id,
                        price=scraped.current_price,
                        original_price=scraped.original_price,
                    )
                    db.add(history)

            await db.commit()

    finally:
        await scraper.close()


async def run_sync():
    async with async_session() as db:
        for store_slug in SCRAPERS:
            await sync_store(store_slug, db)


if __name__ == "__main__":
    asyncio.run(run_sync())
