import asyncio
import httpx

async def test_uzum():
    print("Testing Uzum API...")
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                "https://api.uzum.uz/api/main/search/v2",
                params={"query": "iphone", "offset": 0, "limit": 5},
                headers={"User-Agent": "Mozilla/5.0"}
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

async def test_uzum_v3():
    print("\nTesting Uzum Search V3...")
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                "https://search.uzum.uz/api/v1/search",
                params={"query": "iphone"},
                headers={"User-Agent": "Mozilla/5.0"}
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

async def test_asaxiy():
    print("\nTesting Asaxiy API...")
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                "https://asaxiy.uz/api/v1/search",
                params={"q": "iphone"},
                headers={"User-Agent": "Mozilla/5.0"}
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_uzum())
    asyncio.run(test_uzum_v3())
    asyncio.run(test_asaxiy())
