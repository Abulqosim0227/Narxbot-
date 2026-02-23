import asyncio
from datetime import datetime, timedelta

import httpx
from sqlalchemy import select, update

from api.database import async_session
from api.models import Product


class ProductCleaner:
    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10.0,
            follow_redirects=True
        )

    async def check_olx_product(self, url: str) -> bool:
        try:
            response = await self.client.head(url)
            return response.status_code == 200
        except Exception:
            return False

    async def clean_old_products(self, days: int = 7):
        cutoff = datetime.now() - timedelta(days=days)

        async with async_session() as db:
            result = await db.execute(
                update(Product)
                .where(Product.updated_at < cutoff)
                .where(Product.is_active == True)
                .values(is_active=False)
                .returning(Product.id)
            )
            deactivated = len(result.all())
            await db.commit()

        print(f"Deactivated {deactivated} products older than {days} days")
        return deactivated

    async def validate_products(self, batch_size: int = 50):
        async with async_session() as db:
            result = await db.execute(
                select(Product)
                .where(Product.is_active == True)
                .where(Product.external_id.like("olx_%"))
                .order_by(Product.updated_at.asc())
                .limit(batch_size)
            )
            products = result.scalars().all()

        print(f"Checking {len(products)} products...")

        deactivated = 0
        for product in products:
            is_valid = await self.check_olx_product(product.product_url)

            if not is_valid:
                async with async_session() as db:
                    await db.execute(
                        update(Product)
                        .where(Product.id == product.id)
                        .values(is_active=False)
                    )
                    await db.commit()
                deactivated += 1
                print(f"  Deactivated: {product.name[:50]}")
            else:
                async with async_session() as db:
                    await db.execute(
                        update(Product)
                        .where(Product.id == product.id)
                        .values(updated_at=datetime.now())
                    )
                    await db.commit()

            await asyncio.sleep(0.5)

        print(f"Deactivated {deactivated}/{len(products)} products")
        return deactivated

    async def delete_inactive(self):
        async with async_session() as db:
            result = await db.execute(
                select(Product).where(Product.is_active == False)
            )
            products = result.scalars().all()

            for product in products:
                await db.delete(product)

            await db.commit()

        print(f"Deleted {len(products)} inactive products")
        return len(products)

    async def close(self):
        await self.client.aclose()


async def main():
    cleaner = ProductCleaner()
    try:
        print("=== Product Cleaner ===\n")

        print("1. Deactivating old products...")
        await cleaner.clean_old_products(days=14)

        print("\n2. Validating recent products...")
        await cleaner.validate_products(batch_size=20)

    finally:
        await cleaner.close()


if __name__ == "__main__":
    asyncio.run(main())
