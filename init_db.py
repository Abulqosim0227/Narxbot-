import asyncio
import sys
sys.path.insert(0, ".")

from api.database import engine, Base
from api.models import Store, Product, PriceHistory, User, UserFavorite, PriceAlert

async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created successfully")

    from sqlalchemy.ext.asyncio import AsyncSession
    from api.database import async_session
    from sqlalchemy import select

    async with async_session() as db:
        result = await db.execute(select(Store))
        stores = result.scalars().all()

        if not stores:
            default_stores = [
                Store(name="Uzum", slug="uzum", base_url="https://uzum.uz", api_url="https://api.uzum.uz", priority=10),
                Store(name="Asaxiy", slug="asaxiy", base_url="https://asaxiy.uz", api_url="https://asaxiy.uz/api", priority=9),
                Store(name="Mediapark", slug="mediapark", base_url="https://mediapark.uz", api_url="https://api.mediapark.uz", priority=8),
            ]
            for store in default_stores:
                db.add(store)
            await db.commit()
            print("Default stores added")
        else:
            print("Stores already exist")

if __name__ == "__main__":
    asyncio.run(init())
