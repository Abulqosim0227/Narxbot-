from decimal import Decimal
from typing import Optional

from scraper.base import BaseScraper, ScrapedProduct


class UzumScraper(BaseScraper):
    store_name = "Uzum"
    store_slug = "uzum"
    base_url = "https://uzum.uz"
    api_url = "https://api.uzum.uz"

    async def search(self, query: str, page: int = 1, limit: int = 20) -> list[ScrapedProduct]:
        try:
            offset = (page - 1) * limit
            data = await self.fetch(
                f"{self.api_url}/api/main/search/v2",
                params={
                    "query": query,
                    "offset": offset,
                    "limit": limit,
                },
            )

            products = []
            items = data.get("payload", {}).get("products", [])

            for item in items:
                product = self._parse_product(item)
                if product:
                    products.append(product)

            return products

        except Exception:
            return []

    async def get_product(self, product_id: str) -> Optional[ScrapedProduct]:
        try:
            data = await self.fetch(f"{self.api_url}/api/v2/product/{product_id}")
            payload = data.get("payload", {})
            return self._parse_product(payload) if payload else None

        except Exception:
            return None

    async def get_categories(self) -> list[dict]:
        try:
            data = await self.fetch(f"{self.api_url}/api/main/root-categories")
            return data.get("payload", [])

        except Exception:
            return []

    def _parse_product(self, item: dict) -> Optional[ScrapedProduct]:
        try:
            product_id = str(item.get("id", ""))
            if not product_id:
                return None

            title = item.get("title", "") or item.get("name", "")
            if not title:
                return None

            price_data = item.get("minFullPrice") or item.get("fullPrice") or 0
            price = Decimal(str(price_data)) if price_data else Decimal("0")

            original_price = None
            if item.get("minSellPrice") and item.get("minSellPrice") != price_data:
                original_price = Decimal(str(item.get("minSellPrice")))

            photo = item.get("photos", [{}])[0] if item.get("photos") else {}
            image_url = photo.get("photo", {}).get("800", {}).get("high") if photo else None

            rating = None
            if item.get("rating"):
                rating = Decimal(str(item.get("rating")))

            return ScrapedProduct(
                external_id=product_id,
                name=title,
                slug=item.get("alias", ""),
                description=item.get("description"),
                category=item.get("category", {}).get("title") if item.get("category") else None,
                brand=item.get("brand", {}).get("title") if item.get("brand") else None,
                image_url=image_url,
                product_url=f"{self.base_url}/product/{product_id}",
                current_price=price,
                original_price=original_price,
                rating=rating,
                review_count=item.get("reviewCount", 0) or 0,
                in_stock=item.get("inStock", True),
            )

        except Exception:
            return None
