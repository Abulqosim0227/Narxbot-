# Shared categories for all scrapers
# Priority queries run every 6 hours on API-based stores (Uzum, Asaxiy, Mediapark, Texnomart)
# Full CATEGORIES dict runs 2x/day on OLX deep scraping

PRIORITY_QUERIES = [
    # Phones
    "iPhone", "Samsung Galaxy", "Xiaomi", "Redmi", "Poco", "Huawei", "Honor",
    # Laptops
    "MacBook", "noutbuk", "Lenovo", "HP laptop", "Dell", "Asus", "Acer",
    # TVs
    "televizor", "Samsung TV", "LG TV", "Xiaomi TV",
    # Tablets
    "iPad", "planshet", "Samsung Tab",
    # Headphones & Audio
    "AirPods", "naushnik", "JBL", "kolonka",
    # Watches
    "Apple Watch", "smart soat", "Samsung Watch",
    # Gaming
    "PlayStation", "PS5", "Xbox", "Nintendo",
    # Appliances
    "konditsioner", "muzlatgich", "kir yuvish mashinasi", "changyutgich", "mikrovolnovka",
    # Cameras
    "fotoaparat", "GoPro", "dron",
    # Office/PC
    "monitor", "printer", "klaviatura",
    # Books
    "kitob", "книга", "darslik", "учебник", "roman",
    "bolalar kitob", "she'riyat", "ingliz tili kitob",
    "biznes kitob", "psixologiya kitob", "dasturlash kitob",
    "lug'at", "tarix kitob", "tibbiyot kitob", "fantastika",
]

# Full categories dict for OLX deep scraping (200+ queries across 25 categories)
CATEGORIES = {
    "phones": [
        "iPhone", "Samsung Galaxy", "Xiaomi", "Redmi", "Poco",
        "Huawei", "Honor", "Realme", "Oppo", "Vivo", "OnePlus",
        "Google Pixel", "Nothing Phone", "Tecno", "Infinix"
    ],
    "laptops": [
        "MacBook", "MacBook Pro", "MacBook Air", "Lenovo ThinkPad",
        "Lenovo IdeaPad", "HP Pavilion", "HP EliteBook", "Dell XPS",
        "Dell Inspiron", "Asus ZenBook", "Asus ROG", "Acer Nitro",
        "MSI Gaming", "Microsoft Surface", "Huawei MateBook"
    ],
    "tvs": [
        "Samsung TV", "LG TV", "Sony TV", "Xiaomi TV", "TCL TV",
        "Hisense TV", "Philips TV", "OLED TV", "QLED TV", "Smart TV"
    ],
    "headphones": [
        "AirPods", "AirPods Pro", "Sony WH-1000XM", "Samsung Galaxy Buds",
        "JBL наушники", "Beats", "Bose", "Marshall", "Xiaomi Buds",
        "Huawei FreeBuds", "Nothing Ear"
    ],
    "tablets": [
        "iPad", "iPad Pro", "iPad Air", "Samsung Galaxy Tab",
        "Xiaomi Pad", "Huawei MatePad", "Lenovo Tab"
    ],
    "watches": [
        "Apple Watch", "Samsung Galaxy Watch", "Xiaomi Watch",
        "Huawei Watch", "Amazfit", "Garmin", "smart watch"
    ],
    "gaming": [
        "PlayStation 5", "PS5", "PlayStation 4", "PS4", "Xbox Series",
        "Xbox One", "Nintendo Switch", "игровая приставка"
    ],
    "appliances": [
        "кондиционер", "холодильник", "стиральная машина", "пылесос",
        "микроволновка", "посудомоечная машина", "духовка", "плита газовая",
        "водонагреватель", "бойлер", "вытяжка", "морозильник"
    ],
    "furniture": [
        "диван", "кровать", "шкаф", "стол", "стул", "кресло",
        "комод", "тумба", "полка", "матрас", "мебель для спальни",
        "кухонный гарнитур", "офисная мебель", "детская мебель"
    ],
    "clothing_men": [
        "мужская куртка", "мужские джинсы", "мужская рубашка", "костюм мужской",
        "кроссовки мужские", "мужские ботинки", "мужской свитер", "футболка мужская"
    ],
    "clothing_women": [
        "женское платье", "женская куртка", "женские джинсы", "женская сумка",
        "туфли женские", "женские кроссовки", "блузка", "юбка"
    ],
    "kids": [
        "детская коляска", "детская кроватка", "детская одежда", "игрушки",
        "детский велосипед", "автокресло детское", "памперсы", "детское питание"
    ],
    "beauty": [
        "парфюм", "духи", "косметика", "крем для лица", "шампунь",
        "фен", "утюжок для волос", "эпилятор", "массажер"
    ],
    "sports": [
        "велосипед", "тренажер", "гантели", "беговая дорожка", "самокат",
        "футбольный мяч", "теннисная ракетка", "лыжи", "сноуборд"
    ],
    "cars": [
        "Chevrolet", "Daewoo", "Hyundai", "Kia", "Toyota",
        "BMW", "Mercedes", "Audi", "Volkswagen", "Lexus",
        "Lada", "BYD", "Chery", "Geely", "Haval"
    ],
    "car_parts": [
        "шины", "диски", "аккумулятор авто", "масло моторное", "запчасти",
        "автомагнитола", "видеорегистратор", "навигатор", "автокресло"
    ],
    "real_estate": [
        "квартира продажа", "квартира аренда", "дом продажа", "участок",
        "коммерческая недвижимость", "офис аренда", "склад"
    ],
    "construction": [
        "цемент", "кирпич", "плитка", "ламинат", "обои",
        "краска", "инструменты", "дрель", "перфоратор", "болгарка"
    ],
    "garden": [
        "газонокосилка", "бензопила", "мотоблок", "насос", "теплица",
        "семена", "саженцы", "удобрения"
    ],
    "pets": [
        "собака", "щенок", "кошка", "котенок", "попугай",
        "аквариум", "корм для собак", "корм для кошек"
    ],
    "books": [
        # Existing Russian
        "учебники", "книги", "художественная литература", "детские книги",
        "английский язык книга", "словарь",
        # Uzbek
        "kitob", "darslik", "bolalar kitoblari", "roman", "she'riyat",
        "tarix kitob", "diniy kitoblar", "biznes kitob", "ingliz tili kitob",
        "lug'at", "o'zbek adabiyoti", "dasturlash kitob", "tibbiyot kitob",
        # New Russian
        "бизнес книги", "программирование", "психология книга",
        "история книга", "фантастика", "детектив", "научная литература",
    ],
    "music": [
        "гитара", "пианино", "синтезатор", "скрипка", "барабаны",
        "микрофон", "колонки", "усилитель"
    ],
    "cameras": [
        "фотоаппарат Canon", "фотоаппарат Nikon", "Sony камера", "GoPro",
        "объектив", "штатив", "вспышка", "дрон", "квадрокоптер"
    ],
    "office": [
        "принтер", "сканер", "МФУ", "проектор", "монитор",
        "клавиатура", "мышка", "офисный стул", "письменный стол"
    ],
    "medical": [
        "тонометр", "глюкометр", "ингалятор", "массажное кресло",
        "ортопедический матрас", "слуховой аппарат", "инвалидная коляска"
    ],
    "antiques": [
        "антиквариат", "старинные монеты", "коллекционные", "винтаж",
        "советские", "ретро"
    ],
}
