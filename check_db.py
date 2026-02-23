import asyncio
from sqlalchemy import select, func
from api.database import async_session
from api.models import Product, Store

async def check():
    async with async_session() as db:
        stores = await db.execute(select(Store))
        print("Stores:", [s.name for s in stores.scalars().all()])

        count = await db.execute(select(func.count()).select_from(Product))
        print("Products count:", count.scalar())

if __name__ == "__main__":
    asyncio.run(check())
