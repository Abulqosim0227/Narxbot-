import asyncio
from api.database import async_session
from sqlalchemy import text

async def check():
    async with async_session() as db:
        r = await db.execute(text("SELECT COUNT(*), SUM(CASE WHEN image_url IS NOT NULL THEN 1 ELSE 0 END) FROM products"))
        total, with_img = r.fetchone()
        print(f"Total products: {total}")
        print(f"With images: {with_img}")
        print(f"Without images: {total - with_img}")
        print()

        r2 = await db.execute(text("SELECT name, image_url FROM products WHERE image_url IS NOT NULL LIMIT 5"))
        print("Sample products with images:")
        for name, url in r2.fetchall():
            print(f"  {name[:50]}")
            print(f"    {url}")
            print()

asyncio.run(check())
