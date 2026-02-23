import asyncio
from api.database import async_session
from api.services import SearchService

async def test():
    async with async_session() as db:
        service = SearchService(db)
        products, total, cheapest = await service.search_products(
            query="laptop",
            per_page=5
        )
        print(f"Found {total} products")
        for p in products:
            print(f"  - {p.name}: {p.current_price}")

if __name__ == "__main__":
    asyncio.run(test())
