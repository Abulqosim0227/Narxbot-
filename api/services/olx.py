import re
from decimal import Decimal
from typing import Optional
import httpx


class OLXService:
    BASE_URL = "https://www.olx.uz/api/v1/offers/"

    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10.0
        )

    async def search(
        self,
        query: str,
        limit: int = 10,
        category_id: Optional[int] = None,
    ) -> list[dict]:
        params = {
            "query": query,
            "limit": limit,
        }
        if category_id:
            params["category_id"] = category_id

        try:
            response = await self.client.get(self.BASE_URL, params=params)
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

    async def search_extended(
        self,
        query: str,
        limit: int = 20,
    ) -> list[dict]:
        all_products = []
        seen_ids = set()

        queries = [query]
        words = query.split()
        if len(words) > 1:
            queries.append(words[0])
            queries.append(" ".join(words[:2]))

        for q in queries:
            try:
                response = await self.client.get(
                    self.BASE_URL,
                    params={"query": q, "limit": limit}
                )
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get("data", []):
                        item_id = item.get("id")
                        if item_id and item_id not in seen_ids:
                            seen_ids.add(item_id)
                            product = self._parse_item(item)
                            if product:
                                all_products.append(product)
            except Exception:
                continue

        return all_products[:limit]

    def _parse_item(self, item: dict) -> Optional[dict]:
        try:
            price_data = None
            brand = None
            condition = None

            for param in item.get("params", []):
                if param.get("key") == "price":
                    price_data = param.get("value", {})
                elif param.get("key") == "mobile_phone_manufacturer":
                    brand = param.get("value", {}).get("label")
                elif param.get("key") == "state":
                    condition = param.get("value", {}).get("label")

            if not price_data:
                return None

            price_uzs = price_data.get("converted_value")
            if not price_uzs:
                price_usd = price_data.get("value", 0)
                price_uzs = price_usd * 12000

            photos = item.get("photos", [])
            image_url = None
            if photos:
                link = photos[0].get("link", "")
                image_url = link.replace("{width}", "400").replace("{height}", "300")

            location = item.get("location", {})
            city = location.get("city", {}).get("name", "")

            user = item.get("user", {})
            seller_name = user.get("company_name") or user.get("name", "OLX Seller")

            return {
                "id": item.get("id"),
                "name": self._clean_title(item.get("title", "")),
                "category": "phones",
                "brand": brand,
                "image_url": image_url,
                "product_url": item.get("url", ""),
                "current_price": Decimal(str(int(price_uzs))),
                "original_price": None,
                "rating": None,
                "review_count": 0,
                "in_stock": True,
                "condition": condition,
                "city": city,
                "store": {
                    "id": 100,
                    "name": f"OLX - {seller_name}",
                    "slug": "olx",
                    "logo_url": None,
                },
            }
        except Exception:
            return None

    def _clean_title(self, title: str) -> str:
        title = re.sub(r'[•\u2022]', '', title)
        title = re.sub(r'\s+', ' ', title)
        return title.strip()

    async def close(self):
        await self.client.aclose()
