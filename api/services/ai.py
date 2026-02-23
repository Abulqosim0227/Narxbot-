import json
from typing import Optional

import httpx
from pydantic import BaseModel

from api.config import get_settings

settings = get_settings()


class ParsedQuery(BaseModel):
    product_name: str
    category: Optional[str] = None
    brand: Optional[str] = None
    max_price: Optional[int] = None
    language: str = "uz"


SYSTEM_PROMPT = """You are a product search query parser for Uzbekistan market (OLX.uz, Uzum, Asaxiy).
Extract structured information from user queries in Uzbek, Russian, or English.

IMPORTANT: Expand abbreviated product names to their FULL official names for better search results:
- "Sony MX4" or "Sony XM4" -> "Sony WH-1000XM4"
- "Sony MX5" or "Sony XM5" -> "Sony WH-1000XM5"
- "AirPods Pro" -> "Apple AirPods Pro"
- "Galaxy Buds" -> "Samsung Galaxy Buds"

Return ONLY valid JSON with these fields:
- product_name: The FULL product name for searching (required, use official names)
- category: Product category (phones, laptops, tvs, headphones, appliances, etc.)
- brand: Brand name if mentioned (Samsung, Apple, Xiaomi, Sony, etc.)
- max_price: Maximum budget in UZS if mentioned (integer, no formatting)
- language: Detected language code (uz/ru/en)

Examples:
Query: "Sony MX4 headphones"
{"product_name": "Sony WH-1000XM4", "category": "headphones", "brand": "Sony", "max_price": null, "language": "en"}

Query: "iPhone 15 pro max narxi"
{"product_name": "iPhone 15 Pro Max", "category": "phones", "brand": "Apple", "max_price": null, "language": "uz"}

Query: "Samsung televizor 5 million gacha"
{"product_name": "Samsung televizor", "category": "tvs", "brand": "Samsung", "max_price": 5000000, "language": "uz"}

Query: "ноутбук для программирования до 10 млн"
{"product_name": "ноутбук", "category": "laptops", "brand": null, "max_price": 10000000, "language": "ru"}"""


async def parse_user_query(query: str) -> ParsedQuery:
    if not settings.openrouter_api_key:
        return ParsedQuery(product_name=query, language="uz")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.openrouter_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.openrouter_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": query},
                    ],
                    "temperature": 0.1,
                    "max_tokens": 200,
                },
            )

            if response.status_code != 200:
                return ParsedQuery(product_name=query, language="uz")

            data = response.json()
            content = data["choices"][0]["message"]["content"]

            json_start = content.find("{")
            json_end = content.rfind("}") + 1

            if json_start == -1 or json_end == 0:
                return ParsedQuery(product_name=query, language="uz")

            parsed = json.loads(content[json_start:json_end])
            return ParsedQuery(**parsed)

    except Exception:
        return ParsedQuery(product_name=query, language="uz")
