import asyncio
import logging

from telegram import Update, BotCommand, MenuButtonWebApp, WebAppInfo
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from api.config import get_settings
from bot.handlers.search import start_handler, search_handler, callback_handler, menu_handler
from bot.handlers.alerts import alert_handler
from bot.handlers.notification_checker import check_price_alerts

settings = get_settings()
scheduler = AsyncIOScheduler()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


async def scrape_products_job():
    try:
        from scraper.olx_scraper import OLXScraper
        logging.info("Starting scheduled OLX scrape...")
        scraper = OLXScraper()
        count = await scraper.scrape_all()
        await scraper.close()
        logging.info(f"Scheduled OLX scrape completed: {count} new products")
    except Exception as e:
        logging.error(f"OLX scrape job failed: {e}")


async def scrape_all_stores_job():
    try:
        from scraper.scheduler import run_sync
        logging.info("Starting scheduled all-stores scrape (Uzum/Asaxiy/Mediapark/Texnomart)...")
        await run_sync()
        logging.info("All-stores scrape completed")
    except Exception as e:
        logging.error(f"All-stores scrape job failed: {e}")


async def clean_products_job():
    try:
        from scraper.cleaner import ProductCleaner
        logging.info("Starting scheduled product cleanup...")
        cleaner = ProductCleaner()
        await cleaner.clean_old_products(days=14)
        await cleaner.validate_products(batch_size=50)
        await cleaner.close()
        logging.info("Scheduled cleanup completed")
    except Exception as e:
        logging.error(f"Cleanup job failed: {e}")


# Global reference to bot for scheduler jobs
_bot_instance = None


async def check_alerts_job():
    """Check price alerts and send notifications."""
    global _bot_instance
    if _bot_instance:
        try:
            await check_price_alerts(_bot_instance)
        except Exception as e:
            logging.error(f"Alert check job failed: {e}")


async def setup_bot_commands(application: Application):
    commands = [
        BotCommand("start", "Botni ishga tushirish"),
        BotCommand("menu", "Asosiy menyu"),
        BotCommand("help", "Yordam"),
    ]
    await application.bot.set_my_commands(commands)

    webapp_url = settings.telegram_webhook_url
    if webapp_url:
        await application.bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="NarxBot",
                web_app=WebAppInfo(url=webapp_url)
            )
        )


def create_application() -> Application:
    application = Application.builder().token(settings.telegram_bot_token).build()

    application.add_handler(CommandHandler("start", start_handler))
    application.add_handler(CommandHandler("menu", menu_handler))
    application.add_handler(CommandHandler("help", menu_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_handler))
    application.add_handler(CallbackQueryHandler(alert_handler, pattern=r"^alert:"))
    application.add_handler(CallbackQueryHandler(callback_handler))

    return application


async def run_polling():
    global _bot_instance

    application = create_application()
    await application.initialize()
    await application.start()

    # Store bot instance for scheduler jobs
    _bot_instance = application.bot

    await setup_bot_commands(application)

    # API stores (Uzum, Asaxiy, Mediapark, Texnomart) every 6 hours
    scheduler.add_job(scrape_all_stores_job, 'cron', hour='0,6,12,18', minute=0)
    # OLX deep scrape 2x/day
    scheduler.add_job(scrape_products_job, 'cron', hour='6,18', minute=30)
    scheduler.add_job(clean_products_job, 'cron', hour=3, minute=0)
    # Check price alerts every hour
    scheduler.add_job(check_alerts_job, 'cron', minute=0)
    scheduler.start()
    logging.info("Scheduler: API stores every 6h, OLX 6:30/18:30, cleanup 3:00, alerts hourly")

    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)

    try:
        while True:
            await asyncio.sleep(1)
    except asyncio.CancelledError:
        pass
    finally:
        scheduler.shutdown()
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


def main():
    asyncio.run(run_polling())


if __name__ == "__main__":
    main()
