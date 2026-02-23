import asyncio
import re
from decimal import Decimal
from typing import Optional

import httpx
from sqlalchemy import select

from api.database import async_session
from api.models import Product, Store
from scraper.categories import CATEGORIES


class OLXScraper:
    BASE_URL = "https://www.olx.uz/api/v1/offers/"

    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            timeout=15.0
        )
        self.olx_store_id = None

    async def ensure_olx_store(self):
        async with async_session() as db:
            result = await db.execute(select(Store).where(Store.slug == "olx"))
            store = result.scalar_one_or_none()

            if not store:
                store = Store(
                    name="OLX.uz",
                    slug="olx",
                    base_url="https://www.olx.uz",
                    is_active=True,
                    priority=100,
                )
                db.add(store)
                await db.commit()
                await db.refresh(store)

            self.olx_store_id = store.id
            return store.id

    async def fetch_products(self, query: str, limit: int = 50) -> list[dict]:
        try:
            response = await self.client.get(
                self.BASE_URL,
                params={"query": query, "limit": limit}
            )
            response.raise_for_status()
            data = response.json()
            return data.get("data", [])
        except Exception as e:
            print(f"Error fetching {query}: {e}")
            return []

    def parse_product(self, item: dict, category: str) -> Optional[dict]:
        try:
            price_data = None
            brand = None

            for param in item.get("params", []):
                if param.get("key") == "price":
                    price_data = param.get("value", {})
                elif param.get("key") == "mobile_phone_manufacturer":
                    brand = param.get("value", {}).get("label")

            if not price_data:
                return None

            price_uzs = price_data.get("converted_value")
            if not price_uzs or price_uzs <= 0:
                price_usd = price_data.get("value", 0)
                if price_usd <= 0:
                    return None
                price_uzs = price_usd * 12000

            if price_uzs > 500000000:
                return None

            photos = item.get("photos", [])
            image_url = None
            if photos:
                link = photos[0].get("link", "")
                image_url = link.replace("{width}", "400").replace("{height}", "300")

            title = item.get("title", "")
            title = re.sub(r'[•\u2022]', '', title)
            title = re.sub(r'\s+', ' ', title).strip()

            if not title or len(title) < 5:
                return None

            return {
                "external_id": f"olx_{item.get('id')}",
                "name": title[:200],
                "category": category,
                "brand": brand,
                "image_url": image_url,
                "product_url": item.get("url", ""),
                "current_price": Decimal(str(int(price_uzs))),
                "original_price": None,
                "currency": "UZS",
                "in_stock": True,
                "is_active": True,
                "store_id": self.olx_store_id,
            }
        except Exception:
            return None

    async def save_products(self, products: list[dict]) -> int:
        if not products:
            return 0

        saved = 0
        async with async_session() as db:
            for product_data in products:
                try:
                    result = await db.execute(
                        select(Product).where(
                            Product.store_id == product_data["store_id"],
                            Product.external_id == product_data["external_id"]
                        )
                    )
                    existing = result.scalar_one_or_none()

                    if existing:
                        for key, value in product_data.items():
                            setattr(existing, key, value)
                    else:
                        product = Product(**product_data)
                        db.add(product)
                        saved += 1
                        await db.flush()
                except Exception:
                    await db.rollback()
                    continue

            await db.commit()

        return saved

    async def scrape_category(self, category: str, queries: list[str]) -> int:
        total = 0
        for query in queries:
            print(f"  Scraping: {query}...")
            items = await self.fetch_products(query, limit=40)

            products = []
            for item in items:
                parsed = self.parse_product(item, category)
                if parsed:
                    products.append(parsed)

            saved = await self.save_products(products)
            total += saved
            print(f"    Found {len(items)}, saved {saved} new products")

            await asyncio.sleep(1)

        return total

    async def scrape_all(self):
        print("Starting OLX scraper...")
        await self.ensure_olx_store()

        total_saved = 0
        for category, queries in CATEGORIES.items():
            print(f"\nCategory: {category}")
            saved = await self.scrape_category(category, queries)
            total_saved += saved
            print(f"Category {category}: {saved} new products")

        print(f"\nTotal new products saved: {total_saved}")
        return total_saved

    async def close(self):
        await self.client.aclose()


async def main():
    scraper = OLXScraper()
    try:
        await scraper.scrape_all()
    finally:
        await scraper.close()


if __name__ == "__main__":
    asyncio.run(main())
