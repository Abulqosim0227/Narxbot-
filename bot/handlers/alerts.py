from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select

from api.database import async_session
from api.models import User, PriceAlert
from api.services import SearchService


async def alert_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    telegram_user = update.effective_user
    lang = context.user_data.get("language", "uz")

    if not data.startswith("alert:"):
        return

    product_id = int(data.split(":")[1])

    async with async_session() as db:
        user_query = select(User).where(User.telegram_id == telegram_user.id)
        result = await db.execute(user_query)
        user = result.scalar_one_or_none()

        if not user:
            user = User(
                telegram_id=telegram_user.id,
                username=telegram_user.username,
                first_name=telegram_user.first_name,
                last_name=telegram_user.last_name or "",
                language_code=lang,
            )
            db.add(user)
            await db.flush()

        service = SearchService(db)
        product = await service.get_product_by_id(product_id)

        if not product:
            await query.message.reply_text("Mahsulot topilmadi.")
            return

        target_price = product.current_price * Decimal("0.9")

        existing = await db.execute(
            select(PriceAlert).where(
                PriceAlert.user_id == user.id,
                PriceAlert.product_id == product_id,
                PriceAlert.is_active == True,
            )
        )

        if existing.scalar_one_or_none():
            msg = {
                "uz": "Bu mahsulot uchun bildirishnoma allaqachon mavjud.",
                "ru": "Уведомление для этого товара уже существует.",
            }
            await query.message.reply_text(msg.get(lang, msg["uz"]))
            return

        alert = PriceAlert(
            user_id=user.id,
            product_id=product_id,
            target_price=target_price,
        )
        db.add(alert)
        await db.commit()

    msg = {
        "uz": f"Bildirishnoma qo'shildi! Narx {target_price:,.0f} so'm dan past bo'lganda xabar beramiz.",
        "ru": f"Уведомление добавлено! Сообщим, когда цена упадет ниже {target_price:,.0f} сум.",
    }

    await query.message.reply_text(msg.get(lang, msg["uz"]))
