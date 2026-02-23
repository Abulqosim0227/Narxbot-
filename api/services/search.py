from decimal import Decimal
from typing import Optional

from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.models import Product, Store


class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def search_products(
        self,
        query: str,
        category: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[Decimal] = None,
        max_price: Optional[Decimal] = None,
        store_id: Optional[int] = None,
        in_stock: Optional[bool] = None,
        sort_by: str = "price_asc",
        page: int = 1,
        per_page: int = 20,
    ) -> tuple[list[Product], int, Optional[Product]]:
        base_query = (
            select(Product)
            .options(selectinload(Product.store))
            .where(Product.is_active == True)
        )

        search_pattern = f"%{query.lower()}%"

        if category:
            base_query = base_query.where(
                or_(
                    func.lower(Product.name).like(search_pattern),
                    func.lower(Product.brand).like(search_pattern),
                    func.lower(Product.category) == category.lower(),
                )
            )
        else:
            base_query = base_query.where(
                or_(
                    func.lower(Product.name).like(search_pattern),
                    func.lower(Product.brand).like(search_pattern),
                    func.lower(Product.category).like(search_pattern),
                )
            )

        if brand:
            base_query = base_query.where(func.lower(Product.brand) == brand.lower())

        if min_price is not None:
            base_query = base_query.where(Product.current_price >= min_price)

        if max_price is not None:
            base_query = base_query.where(Product.current_price <= max_price)

        if store_id:
            base_query = base_query.where(Product.store_id == store_id)

        if in_stock is not None:
            base_query = base_query.where(Product.in_stock == in_stock)

        count_query = select(func.count()).select_from(base_query.subquery())
        total = await self.db.scalar(count_query) or 0

        sort_mapping = {
            "price_asc": Product.current_price.asc(),
            "price_desc": Product.current_price.desc(),
            "rating": Product.rating.desc().nullslast(),
            "newest": Product.created_at.desc(),
        }

        base_query = base_query.order_by(sort_mapping.get(sort_by, Product.current_price.asc()))

        offset = (page - 1) * per_page
        base_query = base_query.offset(offset).limit(per_page)

        result = await self.db.execute(base_query)
        products = list(result.scalars().all())

        cheapest = None
        if products:
            cheapest_query = (
                select(Product)
                .options(selectinload(Product.store))
                .where(
                    and_(
                        Product.is_active == True,
                        Product.in_stock == True,
                        or_(
                            func.lower(Product.name).like(search_pattern),
                            func.lower(Product.brand).like(search_pattern),
                        ),
                    )
                )
                .order_by(Product.current_price.asc())
                .limit(1)
            )
            cheapest_result = await self.db.execute(cheapest_query)
            cheapest = cheapest_result.scalar_one_or_none()

        return products, total, cheapest

    async def get_product_by_id(self, product_id: int) -> Optional[Product]:
        query = (
            select(Product)
            .options(selectinload(Product.store))
            .where(Product.id == product_id)
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_stores(self, active_only: bool = True) -> list[Store]:
        query = select(Store).order_by(Store.priority.desc(), Store.name)
        if active_only:
            query = query.where(Store.is_active == True)
        result = await self.db.execute(query)
        return list(result.scalars().all())
