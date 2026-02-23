import asyncio
from sqlalchemy import select, func
from api.database import async_session
from api.models import Product, Store

async def main():
    async with async_session() as db:
        total = await db.scalar(select(func.count()).select_from(Product))
        print(f"Total products: {total}")

        result = await db.execute(
            select(Store.name, func.count(Product.id))
            .join(Product, Store.id == Product.store_id)
            .group_by(Store.name)
        )
        print("\nBy store:")
        for name, count in result.all():
            print(f"  {name}: {count}")

        result = await db.execute(
            select(Product.category, func.count(Product.id))
            .group_by(Product.category)
            .order_by(func.count(Product.id).desc())
        )
        print("\nBy category:")
        for category, count in result.all():
            print(f"  {category}: {count}")

if __name__ == "__main__":
    asyncio.run(main())
