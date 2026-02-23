import asyncio
from api.services.ai import parse_user_query

async def test():
    queries = ["notebooklar", "iPhone 15", "Samsung televizor"]

    for q in queries:
        print(f"\nQuery: {q}")
        result = await parse_user_query(q)
        print(f"  Parsed: {result}")

if __name__ == "__main__":
    asyncio.run(test())
