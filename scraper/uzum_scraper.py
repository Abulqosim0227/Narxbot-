import asyncio
import re
from decimal import Decimal
from typing import Optional

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select

from api.database import async_session
from api.models import Product, Store


UZUM_CATEGORIES = {
    "phones": "smartfony",
    "laptops": "noutbuki",
    "tvs": "televizory",
    "tablets": "planshety",
    "headphones": "naushniki",
    "appliances": "bytovaya-tekhnika",
}


class UzumScraper:
    BASE_URL = "https://uzum.uz"

    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "ru-RU,ru;q=0.9",
            },
            timeout=15.0,
            follow_redirects=True
        )
        self.store_id = None

    async def ensure_store(self):
        async with async_session() as db:
            result = await db.execute(select(Store).where(Store.slug == "uzum"))
            store = result.scalar_one_or_none()

            if not store:
                store = Store(
                    name="Uzum",
                    slug="uzum",
                    base_url="https://uzum.uz",
                    is_active=True,
                    priority=90,
                )
                db.add(store)
                await db.commit()
                await db.refresh(store)

            self.store_id = store.id
            return store.id

    async def search(self, query: str) -> list[dict]:
        try:
            url = f"{self.BASE_URL}/ru/search?query={query}"
            response = await self.client.get(url)

            if response.status_code != 200:
                return []

            soup = BeautifulSoup(response.text, 'html.parser')
            products = []

            product_cards = soup.select('[data-test-id="product-card"]') or soup.select('.product-card')

            for card in product_cards[:20]:
                try:
                    name_el = card.select_one('[data-test-id="product-title"]') or card.select_one('.product-card__title')
                    price_el = card.select_one('[data-test-id="product-price"]') or card.select_one('.product-card__price')
                    link_el = card.select_one('a[href*="/product/"]')
                    img_el = card.select_one('img')

                    if not name_el or not price_el:
                        continue

                    name = name_el.get_text(strip=True)
                    price_text = price_el.get_text(strip=True)
                    price_match = re.search(r'[\d\s]+', price_text.replace(' ', ''))

                    if not price_match:
                        continue

                    price = int(price_match.group().replace(' ', '').replace('\xa0', ''))

                    product_url = ""
                    if link_el:
                        href = link_el.get('href', '')
                        product_url = f"{self.BASE_URL}{href}" if href.startswith('/') else href

                    image_url = img_el.get('src') if img_el else None

                    products.append({
                        "name": name[:200],
                        "current_price": Decimal(str(price)),
                        "product_url": product_url,
                        "image_url": image_url,
                    })
                except Exception:
                    continue

            return products
        except Exception as e:
            print(f"Uzum search error: {e}")
            return []

    async def scrape_category(self, category: str, slug: str) -> int:
        try:
            url = f"{self.BASE_URL}/ru/category/{slug}"
            response = await self.client.get(url)

            if response.status_code != 200:
                print(f"  Failed to fetch {slug}: {response.status_code}")
                return 0

            soup = BeautifulSoup(response.text, 'html.parser')

            script_tags = soup.find_all('script', type='application/json')
            for script in script_tags:
                try:
                    import json
                    data = json.loads(script.string)
                    if 'products' in str(data):
                        print(f"  Found JSON data in {slug}")
                except:
                    pass

            return 0
        except Exception as e:
            print(f"Uzum category error: {e}")
            return 0

    async def close(self):
        await self.client.aclose()


async def main():
    scraper = UzumScraper()
    try:
        await scraper.ensure_store()

        print("Testing Uzum search...")
        products = await scraper.search("iphone")
        print(f"Found {len(products)} products")
        for p in products[:5]:
            print(f"  - {p['name']}: {p['current_price']}")
    finally:
        await scraper.close()


if __name__ == "__main__":
    asyncio.run(main())
