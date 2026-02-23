from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from api.models import Product, PriceHistory, PriceAlert


class PriceService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_price_history(
        self,
        product_id: int,
        days: int = 30,
    ) -> list[PriceHistory]:
        since = datetime.now(timezone.utc) - timedelta(days=days)
        query = (
            select(PriceHistory)
            .where(
                and_(
                    PriceHistory.product_id == product_id,
                    PriceHistory.recorded_at >= since,
                )
            )
            .order_by(PriceHistory.recorded_at.asc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def record_price(
        self,
        product_id: int,
        price: Decimal,
        original_price: Optional[Decimal] = None,
    ) -> PriceHistory:
        history = PriceHistory(
            product_id=product_id,
            price=price,
            original_price=original_price,
        )
        self.db.add(history)
        await self.db.flush()
        return history

    async def check_price_alerts(self, product: Product) -> list[PriceAlert]:
        query = (
            select(PriceAlert)
            .where(
                and_(
                    PriceAlert.product_id == product.id,
                    PriceAlert.is_active == True,
                    PriceAlert.is_triggered == False,
                    PriceAlert.target_price >= product.current_price,
                )
            )
        )
        result = await self.db.execute(query)
        alerts = list(result.scalars().all())

        for alert in alerts:
            alert.is_triggered = True
            alert.triggered_at = datetime.now(timezone.utc)

        if alerts:
            await self.db.flush()

        return alerts

    async def get_lowest_price(self, product_id: int) -> Optional[Decimal]:
        query = (
            select(PriceHistory.price)
            .where(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.price.asc())
            .limit(1)
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_price_stats(self, product_id: int, days: int = 30) -> dict:
        history = await self.get_price_history(product_id, days)

        if not history:
            return {"min": None, "max": None, "avg": None, "count": 0}

        prices = [h.price for h in history]
        return {
            "min": min(prices),
            "max": max(prices),
            "avg": sum(prices) / len(prices),
            "count": len(prices),
        }
