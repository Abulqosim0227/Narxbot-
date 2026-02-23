from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional

import httpx
from pydantic import BaseModel
from tenacity import retry, stop_after_attempt, wait_exponential


class ScrapedProduct(BaseModel):
    external_id: str
    name: str
    slug: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    image_url: Optional[str] = None
    product_url: str
    current_price: Decimal
    original_price: Optional[Decimal] = None
    rating: Optional[Decimal] = None
    review_count: int = 0
    in_stock: bool = True


class BaseScraper(ABC):
    store_name: str
    store_slug: str
    base_url: str
    api_url: Optional[str] = None

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json",
                "Accept-Language": "uz,ru;q=0.9,en;q=0.8",
            },
        )

    async def close(self):
        await self.client.aclose()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def fetch(self, url: str, params: Optional[dict] = None) -> dict:
        response = await self.client.get(url, params=params)
        response.raise_for_status()
        return response.json()

    @abstractmethod
    async def search(self, query: str, page: int = 1, limit: int = 20) -> list[ScrapedProduct]:
        pass

    @abstractmethod
    async def get_product(self, product_id: str) -> Optional[ScrapedProduct]:
        pass

    @abstractmethod
    async def get_categories(self) -> list[dict]:
        pass
