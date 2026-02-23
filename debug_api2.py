import asyncio
import httpx

async def test_uzum_graphql():
    print("Testing Uzum GraphQL...")
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                "https://graphql.uzum.uz/",
                json={
                    "operationName": "getMakeSearch",
                    "variables": {
                        "queryInput": {
                            "text": "iphone",
                            "showAdultContent": "NONE",
                            "pagination": {"offset": 0, "limit": 10}
                        }
                    },
                    "query": """query getMakeSearch($queryInput: MakeSearchQueryInput!) {
                        makeSearch(query: $queryInput) {
                            items {
                                catalogCard {
                                    productId
                                    title
                                    minFullPrice
                                    minSellPrice
                                }
                            }
                        }
                    }"""
                },
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Content-Type": "application/json",
                    "Accept-Language": "uz"
                }
            )
            print(f"Status: {response.status_code}")
            data = response.json()
            print(f"Response: {str(data)[:800]}")
        except Exception as e:
            print(f"Error: {e}")

async def test_uzum_web():
    print("\nTesting Uzum Web Search...")
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        try:
            response = await client.get(
                "https://uzum.uz/uz/search",
                params={"query": "iphone"},
                headers={"User-Agent": "Mozilla/5.0"}
            )
            print(f"Status: {response.status_code}")
            print(f"URL: {response.url}")
        except Exception as e:
            print(f"Error: {e}")

async def test_asaxiy_web():
    print("\nTesting Asaxiy Search Page...")
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        try:
            response = await client.get(
                "https://asaxiy.uz/product/search",
                params={"query": "iphone"},
                headers={"User-Agent": "Mozilla/5.0"}
            )
            print(f"Status: {response.status_code}")
            print(f"Found 'price' in response: {'price' in response.text.lower()}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_uzum_graphql())
    asyncio.run(test_uzum_web())
    asyncio.run(test_asaxiy_web())
