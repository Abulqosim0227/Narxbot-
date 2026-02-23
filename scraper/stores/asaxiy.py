import re
from decimal import Decimal
from html import unescape
from typing import Optional

import httpx

from scraper.base import BaseScraper, ScrapedProduct


class AsaxiyScraper(BaseScraper):
    store_name = "Asaxiy"
    store_slug = "asaxiy"
    base_url = "https://asaxiy.uz"
    api_url = None

    def __init__(self):
        super().__init__()
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "uz,ru;q=0.9,en;q=0.8",
            },
        )

    async def search(self, query: str, page: int = 1, limit: int = 20) -> list[ScrapedProduct]:
        try:
            response = await self.client.get(
                f"{self.base_url}/uz/product",
                params={"key": query, "page": page},
            )
            response.raise_for_status()
            return self._parse_search_html(response.text)[:limit]
        except Exception:
            return []

    async def get_product(self, product_id: str) -> Optional[ScrapedProduct]:
        return None

    async def get_categories(self) -> list[dict]:
        return []

    def _parse_search_html(self, html: str) -> list[ScrapedProduct]:
        products = []
        blocks = re.split(r'product__item d-flex', html)[1:]

        for block in blocks:
            try:
                pid_m = re.search(r'product-name-id-(\d+)', block)
                name_m = re.search(r'product-name-id-\d+"[^>]*>(.*?)</span>', block, re.DOTALL)
                price_m = re.search(r'product-main-price-id-\d+"[^>]*>(.*?)</span>', block, re.DOTALL)
                img_m = re.search(r'data-src="(https://cdn\.asaxiy\.uz[^"]+)"', block)
                link_m = re.search(r'href="(/uz/product/[a-z0-9][\w-]*)"', block)

                if not pid_m or not name_m or not price_m:
                    continue

                pid = pid_m.group(1)
                name = unescape(re.sub(r'<[^>]+>', '', name_m.group(1)).strip())
                if not name:
                    continue

                price_digits = re.sub(r'[^\d]', '', price_m.group(1))
                if not price_digits:
                    continue

                slug = link_m.group(1).split("/product/")[-1] if link_m else pid
                product_url = f"{self.base_url}/uz/product/{slug}"
                image_url = img_m.group(1) if img_m else None

                products.append(ScrapedProduct(
                    external_id=pid,
                    name=name,
                    slug=slug,
                    image_url=image_url,
                    product_url=product_url,
                    current_price=Decimal(price_digits),
                    in_stock=True,
                ))
            except Exception:
                continue

        return products
