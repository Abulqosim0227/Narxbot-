import asyncio
from api.database import async_session
from api.services import SearchService

async def test():
    queries = ["notebooklar", "notebook", "laptops", "laptop", "noutbuk"]

    async with async_session() as db:
        service = SearchService(db)

        for q in queries:
            products, total, cheapest = await service.search_products(query=q, per_page=3)
            print(f"{q}: {total} products found")

if __name__ == "__main__":
    asyncio.run(test())
