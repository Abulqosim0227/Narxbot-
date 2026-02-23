import asyncio
from api.database import async_session
from api.services import SearchService

async def test():
    async with async_session() as db:
        service = SearchService(db)

        print("Test 1: notebooklar with category=laptops")
        products, total, _ = await service.search_products(query="notebooklar", category="laptops", per_page=3)
        print(f"  Found: {total}")
        for p in products:
            print(f"    - {p.name}")

        print("\nTest 2: telefonlar with category=phones")
        products, total, _ = await service.search_products(query="telefonlar", category="phones", per_page=3)
        print(f"  Found: {total}")
        for p in products:
            print(f"    - {p.name}")

if __name__ == "__main__":
    asyncio.run(test())
