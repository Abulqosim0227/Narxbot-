import asyncio
import httpx
import json
import re

async def test_uzum_api_v4():
    print("Testing Uzum API with different endpoints...")
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        endpoints = [
            "https://api.uzum.uz/api/v2/search",
            "https://gateway.uzum.uz/api/v1/search",
            "https://uzum.uz/api/v2/search",
            "https://api.uzum.uz/api/search",
        ]

        for endpoint in endpoints:
            try:
                response = await client.get(
                    endpoint,
                    params={"query": "iphone", "page": 0, "size": 10},
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                        "Accept": "application/json",
                        "x-iid": "test123",
                    }
                )
                print(f"{endpoint}: {response.status_code}")
                if response.status_code == 200:
                    print(f"  Content: {response.text[:200]}")
            except Exception as e:
                print(f"{endpoint}: Error - {e}")

async def test_uzum_catalog():
    print("\nTesting Uzum Catalog API...")
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(
                "https://api.uzum.uz/api/v2/main/searchSuggestions",
                params={"text": "iphone"},
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Accept": "application/json",
                }
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print(f"Response: {response.text[:500]}")
        except Exception as e:
            print(f"Error: {e}")

async def parse_uzum_html():
    print("\nParsing Uzum HTML for JSON data...")
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        response = await client.get(
            "https://uzum.uz/uz/search",
            params={"query": "iphone"},
            headers={"User-Agent": "Mozilla/5.0"}
        )

        json_match = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.+?)</script>', response.text)
        if json_match:
            data = json.loads(json_match.group(1))
            props = data.get("props", {}).get("pageProps", {})
            print(f"Found NEXT_DATA keys: {list(props.keys())[:10]}")

            if "searchResult" in props:
                results = props["searchResult"]
                print(f"Search results: {str(results)[:500]}")

if __name__ == "__main__":
    asyncio.run(test_uzum_api_v4())
    asyncio.run(test_uzum_catalog())
    asyncio.run(parse_uzum_html())
