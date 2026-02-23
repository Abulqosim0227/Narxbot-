import asyncio
import re
from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional
from datetime import datetime

import httpx
from playwright.async_api import async_playwright, Page
from sqlalchemy import select

from api.database import async_session
from api.models import Product, Store


class BaseScraper(ABC):
    name: str = "base"
    base_url: str = ""
    priority: int = 0

    def __init__(self):
        self.store_id = None

    async def ensure_store(self):
        async with async_session() as db:
            result = await db.execute(select(Store).where(Store.slug == self.name))
            store = result.scalar_one_or_none()

            if not store:
                store = Store(
                    name=self.name.title(),
                    slug=self.name,
                    base_url=self.base_url,
                    is_active=True,
                    priority=self.priority,
                )
                db.add(store)
                await db.commit()
                await db.refresh(store)

            self.store_id = store.id

    @abstractmethod
    async def search(self, query: str, limit: int = 20) -> list[dict]:
        pass

    async def save_products(self, products: list[dict], category: str = None) -> int:
        if not products:
            return 0

        saved = 0
        async with async_session() as db:
            for p in products:
                try:
                    external_id = f"{self.name}_{p.get('id', hash(p['product_url']))}"

                    result = await db.execute(
                        select(Product).where(
                            Product.store_id == self.store_id,
                            Product.external_id == external_id
                        )
                    )
                    existing = result.scalar_one_or_none()

                    product_data = {
                        "store_id": self.store_id,
                        "external_id": external_id,
                        "name": p["name"][:200],
                        "category": category or p.get("category"),
                        "brand": p.get("brand"),
                        "image_url": p.get("image_url"),
                        "product_url": p["product_url"],
                        "current_price": p["current_price"],
                        "original_price": p.get("original_price"),
                        "currency": "UZS",
                        "in_stock": p.get("in_stock", True),
                        "is_active": True,
                    }

                    if existing:
                        for key, value in product_data.items():
                            setattr(existing, key, value)
                    else:
                        product = Product(**product_data)
                        db.add(product)
                        saved += 1
                        await db.flush()
                except Exception:
                    continue

            await db.commit()

        return saved


class OLXScraper(BaseScraper):
    name = "olx"
    base_url = "https://www.olx.uz"
    priority = 100

    def __init__(self):
        super().__init__()
        self.client = httpx.AsyncClient(
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15.0
        )

    async def search(self, query: str, limit: int = 20) -> list[dict]:
        try:
            response = await self.client.get(
                "https://www.olx.uz/api/v1/offers/",
                params={"query": query, "limit": limit}
            )
            response.raise_for_status()
            data = response.json()

            products = []
            for item in data.get("data", []):
                product = self._parse_item(item)
                if product:
                    products.append(product)

            return products
        except Exception:
            return []

    def _parse_item(self, item: dict) -> Optional[dict]:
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

            return {
                "id": item.get("id"),
                "name": title,
                "brand": brand,
                "image_url": image_url,
                "product_url": item.get("url", ""),
                "current_price": Decimal(str(int(price_uzs))),
                "in_stock": True,
            }
        except Exception:
            return None

    async def close(self):
        await self.client.aclose()


class UzumScraper(BaseScraper):
    name = "uzum"
    base_url = "https://uzum.uz"
    priority = 90

    def __init__(self):
        super().__init__()
        self.browser = None
        self.context = None

    async def init_browser(self):
        if not self.browser:
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.launch(headless=True)
            self.context = await self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )

    async def search(self, query: str, limit: int = 20) -> list[dict]:
        try:
            await self.init_browser()
            page = await self.context.new_page()

            url = f"{self.base_url}/ru/search?query={query}"
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            await page.wait_for_timeout(3000)

            products = await page.evaluate("""
                () => {
                    const items = [];
                    const cards = document.querySelectorAll('[class*="product-card"], [class*="ProductCard"]');

                    cards.forEach(card => {
                        try {
                            const nameEl = card.querySelector('[class*="title"], [class*="name"], h3, h4');
                            const priceEl = card.querySelector('[class*="price"], [class*="Price"]');
                            const linkEl = card.querySelector('a[href*="/product/"]');
                            const imgEl = card.querySelector('img');

                            if (nameEl && priceEl) {
                                const priceText = priceEl.innerText.replace(/[^0-9]/g, '');
                                items.push({
                                    name: nameEl.innerText.trim(),
                                    price: parseInt(priceText) || 0,
                                    url: linkEl ? linkEl.href : '',
                                    image: imgEl ? imgEl.src : ''
                                });
                            }
                        } catch(e) {}
                    });

                    return items.slice(0, 20);
                }
            """)

            await page.close()

            return [
                {
                    "id": hash(p["url"]),
                    "name": p["name"],
                    "product_url": p["url"],
                    "image_url": p["image"],
                    "current_price": Decimal(str(p["price"])) if p["price"] > 0 else None,
                    "in_stock": True,
                }
                for p in products if p["price"] > 0
            ][:limit]
        except Exception as e:
            print(f"Uzum search error: {e}")
            return []

    async def close(self):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()


class AsaxiyScraper(BaseScraper):
    name = "asaxiy"
    base_url = "https://asaxiy.uz"
    priority = 85

    def __init__(self):
        super().__init__()
        self.browser = None
        self.context = None

    async def init_browser(self):
        if not self.browser:
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.launch(headless=True)
            self.context = await self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )

    async def search(self, query: str, limit: int = 20) -> list[dict]:
        try:
            await self.init_browser()
            page = await self.context.new_page()

            url = f"{self.base_url}/product/search?key={query}"
            await page.goto(url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(2000)

            products = await page.evaluate("""
                () => {
                    const items = [];
                    const cards = document.querySelectorAll('.product__item, .product-card, [class*="product"]');

                    cards.forEach(card => {
                        try {
                            const nameEl = card.querySelector('.product__item-title, .product-name, h3, a[class*="title"]');
                            const priceEl = card.querySelector('.product__item-price, .price, [class*="price"]');
                            const linkEl = card.querySelector('a[href*="/product/"]');
                            const imgEl = card.querySelector('img');

                            if (nameEl && priceEl) {
                                const priceText = priceEl.innerText.replace(/[^0-9]/g, '');
                                items.push({
                                    name: nameEl.innerText.trim(),
                                    price: parseInt(priceText) || 0,
                                    url: linkEl ? linkEl.href : '',
                                    image: imgEl ? imgEl.src : ''
                                });
                            }
                        } catch(e) {}
                    });

                    return items.slice(0, 20);
                }
            """)

            await page.close()

            return [
                {
                    "id": hash(p["url"]),
                    "name": p["name"],
                    "product_url": p["url"],
                    "image_url": p["image"],
                    "current_price": Decimal(str(p["price"])) if p["price"] > 0 else None,
                    "in_stock": True,
                }
                for p in products if p["price"] > 0
            ][:limit]
        except Exception as e:
            print(f"Asaxiy search error: {e}")
            return []

    async def close(self):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()


class UniversalScraper:
    def __init__(self):
        self.scrapers = [
            OLXScraper(),
            UzumScraper(),
            AsaxiyScraper(),
        ]

    async def init_all(self):
        for scraper in self.scrapers:
            await scraper.ensure_store()

    async def search_all(self, query: str, limit: int = 10) -> list[dict]:
        all_products = []

        tasks = [scraper.search(query, limit) for scraper in self.scrapers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for i, result in enumerate(results):
            if isinstance(result, list):
                for p in result:
                    p["source"] = self.scrapers[i].name
                    all_products.append(p)

        all_products.sort(key=lambda x: x.get("current_price", Decimal("999999999")))

        return all_products

    async def close_all(self):
        for scraper in self.scrapers:
            if hasattr(scraper, 'close'):
                await scraper.close()


async def test():
    print("Testing Universal Scraper...")

    scraper = UniversalScraper()
    await scraper.init_all()

    print("\nSearching for 'iPhone 15'...")
    products = await scraper.search_all("iPhone 15", limit=5)

    print(f"Found {len(products)} products:\n")
    for p in products[:10]:
        source = p.get("source", "unknown")
        name = p.get("name", "")[:50]
        price = p.get("current_price", 0)
        print(f"  [{source.upper()}] {name} - {price:,.0f} UZS")

    await scraper.close_all()


if __name__ == "__main__":
    asyncio.run(test())
