from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from api.config import get_settings

settings = get_settings()


def get_main_keyboard(language: str = "uz") -> InlineKeyboardMarkup:
    texts = {
        "uz": {
            "search": "Qidirish",
            "favorites": "Sevimlilar",
            "alerts": "Bildirishnomalar",
        },
        "ru": {
            "search": "Поиск",
            "favorites": "Избранное",
            "alerts": "Уведомления",
        },
    }

    t = texts.get(language, texts["uz"])

    buttons = [
        [
            InlineKeyboardButton(t["search"], callback_data="search"),
            InlineKeyboardButton(t["favorites"], callback_data="favorites"),
        ],
        [
            InlineKeyboardButton(t["alerts"], callback_data="alerts"),
        ],
    ]

    return InlineKeyboardMarkup(buttons)


def get_product_keyboard(product_url: str, product_id: int, language: str = "uz") -> InlineKeyboardMarkup:
    texts = {
        "uz": {
            "buy": "Sotib olish",
            "alert": "Narx tushsa xabar",
            "favorite": "Sevimlilarga",
        },
        "ru": {
            "buy": "Купить",
            "alert": "Уведомить о скидке",
            "favorite": "В избранное",
        },
    }

    t = texts.get(language, texts["uz"])

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t["buy"], url=product_url),
        ],
        [
            InlineKeyboardButton(t["alert"], callback_data=f"alert:{product_id}"),
            InlineKeyboardButton(t["favorite"], callback_data=f"fav:{product_id}"),
        ],
    ])


def get_search_results_keyboard(products: list, language: str = "uz") -> InlineKeyboardMarkup:
    texts = {
        "uz": {"more": "Ko'proq ko'rish"},
        "ru": {"more": "Показать больше"},
    }

    t = texts.get(language, texts["uz"])

    buttons = []
    for i, product in enumerate(products[:5]):
        buttons.append([
            InlineKeyboardButton(
                f"{i+1}. {product.get('name', '')[:30]}",
                callback_data=f"product:{product.get('id')}",
            )
        ])

    buttons.append([
        InlineKeyboardButton(t["more"], callback_data="more_results"),
    ])

    return InlineKeyboardMarkup(buttons)
