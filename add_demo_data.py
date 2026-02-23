import asyncio
from decimal import Decimal
from sqlalchemy import select
from api.database import async_session
from api.models import Store, Product

DEMO_PRODUCTS = [
    {"name": "iPhone 15 Pro Max 256GB", "brand": "Apple", "category": "phones", "price": 18500000, "store": "uzum"},
    {"name": "iPhone 15 Pro 128GB", "brand": "Apple", "category": "phones", "price": 15900000, "store": "asaxiy"},
    {"name": "iPhone 15 128GB", "brand": "Apple", "category": "phones", "price": 12500000, "store": "mediapark"},
    {"name": "iPhone 14 Pro Max 256GB", "brand": "Apple", "category": "phones", "price": 14200000, "store": "uzum"},
    {"name": "Samsung Galaxy S24 Ultra 256GB", "brand": "Samsung", "category": "phones", "price": 16800000, "store": "uzum"},
    {"name": "Samsung Galaxy S24+ 256GB", "brand": "Samsung", "category": "phones", "price": 13500000, "store": "asaxiy"},
    {"name": "Samsung Galaxy A54 128GB", "brand": "Samsung", "category": "phones", "price": 4200000, "store": "mediapark"},
    {"name": "Xiaomi 14 Ultra 512GB", "brand": "Xiaomi", "category": "phones", "price": 12900000, "store": "uzum"},
    {"name": "Xiaomi Redmi Note 13 Pro 256GB", "brand": "Xiaomi", "category": "phones", "price": 3800000, "store": "asaxiy"},
    {"name": "Xiaomi Poco X6 Pro 256GB", "brand": "Xiaomi", "category": "phones", "price": 4500000, "store": "mediapark"},
    {"name": "MacBook Pro 14 M3 Pro 512GB", "brand": "Apple", "category": "laptops", "price": 32000000, "store": "uzum"},
    {"name": "MacBook Air 15 M3 256GB", "brand": "Apple", "category": "laptops", "price": 18500000, "store": "asaxiy"},
    {"name": "Lenovo ThinkPad X1 Carbon", "brand": "Lenovo", "category": "laptops", "price": 22000000, "store": "mediapark"},
    {"name": "ASUS ROG Strix G16 RTX 4070", "brand": "ASUS", "category": "laptops", "price": 28000000, "store": "uzum"},
    {"name": "HP Pavilion 15 i7 16GB", "brand": "HP", "category": "laptops", "price": 12500000, "store": "asaxiy"},
    {"name": "Samsung 65 Neo QLED 4K TV", "brand": "Samsung", "category": "tvs", "price": 18000000, "store": "uzum"},
    {"name": "LG 55 OLED C3 4K TV", "brand": "LG", "category": "tvs", "price": 22000000, "store": "asaxiy"},
    {"name": "Sony Bravia 55 X90L 4K TV", "brand": "Sony", "category": "tvs", "price": 15500000, "store": "mediapark"},
    {"name": "Artel 50 4K Smart TV", "brand": "Artel", "category": "tvs", "price": 4200000, "store": "uzum"},
    {"name": "Samsung 43 Crystal UHD 4K", "brand": "Samsung", "category": "tvs", "price": 5800000, "store": "asaxiy"},
    {"name": "Midea Konditsioner 12000 BTU", "brand": "Midea", "category": "appliances", "price": 4500000, "store": "uzum"},
    {"name": "Samsung Konditsioner 18000 BTU", "brand": "Samsung", "category": "appliances", "price": 7200000, "store": "asaxiy"},
    {"name": "Artel Muzlatgich 2 kamerali", "brand": "Artel", "category": "appliances", "price": 5800000, "store": "mediapark"},
    {"name": "Samsung Kir yuvish mashinasi 8kg", "brand": "Samsung", "category": "appliances", "price": 6500000, "store": "uzum"},
    {"name": "LG Kir yuvish mashinasi 10kg", "brand": "LG", "category": "appliances", "price": 8200000, "store": "asaxiy"},
]

async def add_demo():
    print("Adding demo products...")
    async with async_session() as db:
        stores_result = await db.execute(select(Store))
        stores = {s.slug: s for s in stores_result.scalars().all()}

        for i, p in enumerate(DEMO_PRODUCTS):
            store = stores.get(p["store"])
            if not store:
                continue

            product = Product(
                store_id=store.id,
                external_id=f"demo_{i+1}",
                name=p["name"],
                slug=f"demo-product-{i+1}",
                category=p["category"],
                brand=p["brand"],
                image_url=None,
                product_url=f"{store.base_url}/product/demo-{i+1}",
                current_price=Decimal(str(p["price"])),
                original_price=Decimal(str(int(p["price"] * 1.1))),
                rating=Decimal("4.5"),
                review_count=100,
                in_stock=True,
            )
            db.add(product)

        await db.commit()

        count_result = await db.execute(select(Product))
        print(f"Total products: {len(count_result.scalars().all())}")

if __name__ == "__main__":
    asyncio.run(add_demo())
