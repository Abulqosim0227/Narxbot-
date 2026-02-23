import asyncio
import logging
from datetime import datetime

from telegram import Bot
from sqlalchemy import select, and_

from api.database import async_session
from api.models import Product, PriceAlert, User

logger = logging.getLogger(__name__)


async def check_price_alerts(bot: Bot):
    """Check all active price alerts and send notifications if price dropped."""
    logger.info("Checking price alerts...")

    async with async_session() as db:
        # Get all active alerts with their products and users
        query = (
            select(PriceAlert, Product, User)
            .join(Product, PriceAlert.product_id == Product.id)
            .join(User, PriceAlert.user_id == User.id)
            .where(
                and_(
                    PriceAlert.is_active == True,
                    PriceAlert.is_triggered == False,
                    Product.is_active == True,
                )
            )
        )

        result = await db.execute(query)
        alerts_data = result.all()

        notifications_sent = 0

        for alert, product, user in alerts_data:
            # Check if current price is at or below target
            if product.current_price <= alert.target_price:
                try:
                    # Send notification
                    message = (
                        f"🔔 Narx tushdi!\n\n"
                        f"📦 {product.name}\n"
                        f"💰 Yangi narx: {product.current_price:,.0f} so'm\n"
                        f"🎯 Sizning maqsadingiz: {alert.target_price:,.0f} so'm\n"
                        f"🏪 {product.store.name if product.store else 'N/A'}\n\n"
                        f"🔗 {product.product_url}"
                    )

                    await bot.send_message(
                        chat_id=user.telegram_id,
                        text=message,
                    )

                    # Mark alert as triggered
                    alert.is_triggered = True
                    alert.triggered_at = datetime.utcnow()
                    notifications_sent += 1

                    logger.info(f"Sent price alert to user {user.telegram_id} for product {product.id}")

                except Exception as e:
                    logger.error(f"Failed to send alert to user {user.telegram_id}: {e}")

                # Small delay to avoid rate limiting
                await asyncio.sleep(0.1)

        await db.commit()

    logger.info(f"Price alert check complete. Sent {notifications_sent} notifications.")
    return notifications_sent


async def check_alerts_job(context):
    """Scheduled job wrapper for checking price alerts."""
    bot = context.application.bot
    await check_price_alerts(bot)
