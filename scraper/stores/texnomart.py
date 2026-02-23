from decimal import Decimal
from typing import Optional

from scraper.base import BaseScraper, ScrapedProduct


class TexnomartScraper(BaseScraper):
    store_name = "Texnomart"
    store_slug = "texnomart"
    base_url = "https://texnomart.uz"
    api_url = "https://gateway.texnomart.uz"

    async def search(self, query: str, page: int = 1, limit: int = 20) -> list[ScrapedProduct]:
        try:
            data = await self.fetch(
                f"{self.api_url}/api/v1/products/search",
                params={
                    "q": query,
                    "page": page,
                    "per_page": limit,
                },
            )

            products = []
            items = data.get("data", {}).get("products", [])
            if not items:
                items = data.get("data", [])

            for item in items:
                product = self._parse_product(item)
                if product:
                    products.append(product)

            return products

        except Exception:
            return []

    async def get_product(self, product_id: str) -> Optional[ScrapedProduct]:
        try:
            data = await self.fetch(f"{self.api_url}/api/v1/products/{product_id}")
            item = data.get("data", {})
            return self._parse_product(item) if item else None

        except Exception:
            return None

    async def get_categories(self) -> list[dict]:
        try:
            data = await self.fetch(f"{self.api_url}/api/v1/categories")
            return data.get("data", [])

        except Exception:
            return []

    def _parse_product(self, item: dict) -> Optional[ScrapedProduct]:
        try:
            product_id = str(item.get("id", ""))
            if not product_id:
                return None

            name = item.get("name", "") or item.get("title", "")
            if not name:
                return None

            price = item.get("sale_price") or item.get("price") or 0
            price = Decimal(str(price))

            original_price = None
            old = item.get("old_price") or item.get("price")
            if old and Decimal(str(old)) != price:
                original_price = Decimal(str(old))

            image_url = item.get("image") or item.get("main_image")
            if image_url and not image_url.startswith("http"):
                image_url = f"{self.base_url}{image_url}"

            slug = item.get("slug", "")
            product_url = f"{self.base_url}/product/{slug}" if slug else f"{self.base_url}/product/{product_id}"

            rating = None
            if item.get("rating"):
                rating = Decimal(str(item.get("rating")))

            return ScrapedProduct(
                external_id=product_id,
                name=name,
                slug=slug,
                description=item.get("description"),
                category=item.get("category", {}).get("name") if item.get("category") else None,
                brand=item.get("brand", {}).get("name") if item.get("brand") else None,
                image_url=image_url,
                product_url=product_url,
                current_price=price,
                original_price=original_price,
                rating=rating,
                review_count=item.get("reviews_count", 0) or 0,
                in_stock=item.get("in_stock", True),
            )

        except Exception:
            return None
