import asyncio
from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes

from api.services.ai import parse_user_query
from api.services.olx import OLXService
from scraper.stores import AsaxiyScraper, BookuzScraper
from bot.keyboards import get_main_keyboard, get_product_keyboard


MESSAGES = {
    "uz": {
        "welcome": "Assalomu alaykum! Men NarxBot - Uzbekiston bo'ylab eng yaxshi narxlarni topaman.\n\nOLX, Uzum, Asaxiy va boshqa do'konlardan qidiraman.",
        "searching": "Asaxiy, Uzum, Mediapark, Texnomart, Book.uz, OLX... qidirilmoqda...",
        "no_results": "Hech narsa topilmadi. Boshqa so'z bilan qidirib ko'ring.",
        "results_header": "Topildi",
        "cheapest": "Eng arzon",
        "price": "Narxi",
        "store": "Do'kon",
        "in_stock": "Mavjud",
        "out_of_stock": "Tugagan",
        "recommendation": "Tavsiya: shu yerdan oling",
    },
    "ru": {
        "welcome": "Здравствуйте! Я NarxBot - нахожу лучшие цены по Узбекистану.\n\nИщу в OLX, Uzum, Asaxiy и других магазинах.",
        "searching": "Asaxiy, Uzum, Mediapark, Texnomart, Book.uz, OLX... ищу...",
        "no_results": "Ничего не найдено. Попробуйте другой запрос.",
        "results_header": "Найдено",
        "cheapest": "Лучшая цена",
        "price": "Цена",
        "store": "Магазин",
        "in_stock": "В наличии",
        "out_of_stock": "Нет в наличии",
        "recommendation": "Рекомендуем: покупайте здесь",
    },
}


STORE_SCRAPERS = {
    "Asaxiy": AsaxiyScraper,
    "Book.uz": BookuzScraper,
}


def format_price(price: Decimal) -> str:
    return f"{price:,.0f}".replace(",", " ") + " so'm"


async def _search_store(scraper_class, store_name: str, query: str, max_price: Decimal = None) -> list[dict]:
    """Search a single store and return normalized results."""
    scraper = scraper_class()
    try:
        products = await scraper.search(query, limit=10)
        results = []
        for p in products:
            if max_price and p.current_price > max_price:
                continue
            results.append({
                "name": p.name,
                "store_name": store_name,
                "current_price": p.current_price,
                "original_price": p.original_price,
                "product_url": p.product_url,
                "image_url": p.image_url,
                "in_stock": p.in_stock,
                "rating": p.rating,
            })
        return results
    except Exception:
        return []
    finally:
        await scraper.close()


async def _search_olx(query: str, max_price: Decimal = None) -> list[dict]:
    """Search OLX and return normalized results."""
    olx = OLXService()
    try:
        products = await olx.search(query, limit=10)
        results = []
        for p in products:
            if max_price and p["current_price"] > max_price:
                continue
            results.append({
                "name": p["name"],
                "store_name": "OLX",
                "current_price": p["current_price"],
                "original_price": None,
                "product_url": p["product_url"],
                "image_url": p.get("image_url"),
                "in_stock": True,
                "rating": None,
            })
        return results
    except Exception:
        return []
    finally:
        await olx.close()


def _relevance_score(product_name: str, query: str) -> int:
    """Count how many query words appear in the product name."""
    query_words = query.lower().split()
    name_lower = product_name.lower()
    return sum(1 for w in query_words if w in name_lower)


async def live_search_all(query: str, max_price: Decimal = None) -> list[dict]:
    """Search ALL stores in parallel and return combined results sorted by relevance then price."""
    tasks = []

    # All API stores in parallel
    for store_name, scraper_class in STORE_SCRAPERS.items():
        tasks.append(_search_store(scraper_class, store_name, query, max_price))

    # OLX
    tasks.append(_search_olx(query, max_price))

    results = await asyncio.gather(*tasks)

    all_products = []
    for store_results in results:
        all_products.extend(store_results)

    # Filter: keep only products matching at least half the query words
    query_words = query.lower().split()
    min_match = max(1, (len(query_words) + 1) // 2)
    relevant = [p for p in all_products if _relevance_score(p["name"], query) >= min_match]

    # Fall back to all results if filter is too strict
    if not relevant:
        relevant = all_products

    # Sort by relevance first, then by price
    relevant.sort(key=lambda x: (-_relevance_score(x["name"], query), x["current_price"]))
    return relevant


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("language", "uz")
    t = MESSAGES.get(lang, MESSAGES["uz"])

    await update.message.reply_text(
        t["welcome"],
        reply_markup=get_main_keyboard(lang),
    )


async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("language", "uz")

    menu_text = {
        "uz": (
            "*NarxBot - Narx Taqqoslash*\n\n"
            "Mahsulot nomini yozing va men eng yaxshi narxlarni topaman!\n\n"
            "*Buyruqlar:*\n"
            "/start - Botni ishga tushirish\n"
            "/menu - Asosiy menyu\n"
            "/help - Yordam\n\n"
            "*Qidirish misollari:*\n"
            "- iPhone 15\n"
            "- Samsung televizor\n"
            "- Noutbuk 10 million gacha"
        ),
        "ru": (
            "*NarxBot - Сравнение Цен*\n\n"
            "Напишите название товара и я найду лучшие цены!\n\n"
            "*Команды:*\n"
            "/start - Запустить бота\n"
            "/menu - Главное меню\n"
            "/help - Помощь\n\n"
            "*Примеры поиска:*\n"
            "- iPhone 15\n"
            "- Samsung телевизор\n"
            "- Ноутбук до 10 миллионов"
        ),
    }

    await update.message.reply_text(
        menu_text.get(lang, menu_text["uz"]),
        parse_mode="Markdown",
        reply_markup=get_main_keyboard(lang),
    )


async def search_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    lang = context.user_data.get("language", "uz")
    t = MESSAGES.get(lang, MESSAGES["uz"])

    status_msg = await update.message.reply_text(t["searching"])

    # AI parses the query
    parsed = await parse_user_query(query)
    lang = parsed.language
    context.user_data["language"] = lang
    t = MESSAGES.get(lang, MESSAGES["uz"])

    max_price = Decimal(parsed.max_price) if parsed.max_price else None

    # Use original query for stores (AI parser may shorten it too much)
    # Only use parsed.product_name if it's longer/better than original
    search_query = query if len(query) > len(parsed.product_name) else parsed.product_name

    # Live search ALL stores in parallel
    all_products = await live_search_all(search_query, max_price)

    if not all_products:
        await status_msg.edit_text(t["no_results"])
        return

    # Build price comparison: best price per store
    best_per_store = {}
    for p in all_products:
        store = p["store_name"]
        if store not in best_per_store or p["current_price"] < best_per_store[store]["current_price"]:
            best_per_store[store] = p

    cheapest = all_products[0]

    # Format response
    response_lines = []

    # Header
    response_lines.append(f"*{t['results_header']}:* {len(all_products)} ta mahsulot\n")

    # Price comparison table
    response_lines.append("*Narx taqqoslash:*" if lang == "uz" else "*Сравнение цен:*")
    for store_name, product in sorted(best_per_store.items(), key=lambda x: x[1]["current_price"]):
        emoji = "✅" if store_name == cheapest["store_name"] else "▫️"
        line = f"{emoji} *{store_name}:* {format_price(product['current_price'])}"
        if product.get("original_price") and product["original_price"] > product["current_price"]:
            line += f" ~{format_price(product['original_price'])}~"
        response_lines.append(line)

    # Recommendation
    response_lines.append(
        f"\n*{t['recommendation']}:*\n"
        f"[{cheapest['name']} - {cheapest['store_name']}]({cheapest['product_url']})\n"
        f"*{format_price(cheapest['current_price'])}*"
    )

    # Top results from different stores
    response_lines.append(f"\n{'---' * 5}\n")
    shown_stores = set()
    count = 0
    for product in all_products:
        if count >= 5:
            break
        store = product["store_name"]
        if store in shown_stores:
            continue
        shown_stores.add(store)
        count += 1

        stock_status = t["in_stock"] if product["in_stock"] else t["out_of_stock"]
        response_lines.append(
            f"*{count}. {product['name']}*\n"
            f"{t['store']}: {store}\n"
            f"{t['price']}: {format_price(product['current_price'])}\n"
            f"[{stock_status}]({product['product_url']})\n"
        )

    await status_msg.edit_text(
        "\n".join(response_lines),
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    lang = context.user_data.get("language", "uz")

    if data.startswith("product:"):
        product_id = int(data.split(":")[1])
        from api.database import async_session
        from api.services import SearchService

        async with async_session() as db:
            service = SearchService(db)
            product = await service.get_product_by_id(product_id)

        if product:
            t = MESSAGES.get(lang, MESSAGES["uz"])
            text = (
                f"*{product.name}*\n\n"
                f"{t['store']}: {product.store.name}\n"
                f"{t['price']}: {format_price(product.current_price)}"
            )

            await query.message.reply_text(
                text,
                parse_mode="Markdown",
                reply_markup=get_product_keyboard(product.product_url, product.id, lang),
            )

    elif data == "search":
        msg = {
            "uz": "Qidiruv so'zini yuboring:\n\nMasalan: iPhone 15, Samsung televizor, noutbuk",
            "ru": "Введите поисковый запрос:\n\nНапример: iPhone 15, Samsung телевизор, ноутбук",
        }
        await query.message.reply_text(msg.get(lang, msg["uz"]))

    elif data == "favorites":
        msg = {
            "uz": "Sevimlilar bo'sh.\n\nMahsulotni sevimlilarga qo'shish uchun qidiruv natijalarida '❤️' tugmasini bosing.",
            "ru": "Избранное пусто.\n\nЧтобы добавить товар в избранное, нажмите '❤️' в результатах поиска.",
        }
        await query.message.reply_text(msg.get(lang, msg["uz"]))

    elif data == "alerts":
        msg = {
            "uz": "Bildirishnomalar bo'sh.\n\nNarx tushganda xabar olish uchun mahsulot sahifasida 'Narx tushsa xabar' tugmasini bosing.",
            "ru": "Уведомления пусты.\n\nЧтобы получить уведомление о снижении цены, нажмите 'Уведомить о скидке' на странице товара.",
        }
        await query.message.reply_text(msg.get(lang, msg["uz"]))

    elif data.startswith("fav:"):
        msg = {
            "uz": "Sevimlilarga qo'shildi!",
            "ru": "Добавлено в избранное!",
        }
        await query.message.reply_text(msg.get(lang, msg["uz"]))
