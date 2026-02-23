import re
from decimal import Decimal
from typing import Optional

from scraper.base import BaseScraper, ScrapedProduct


class BookuzScraper(BaseScraper):
    store_name = "Book.uz"
    store_slug = "bookuz"
    base_url = "https://book.uz"
    api_url = None
    _image_base = "https://backend.book.uz/user-api/"

    def __init__(self):
        super().__init__()
        self._build_id: Optional[str] = None
        self._cached_books: Optional[list[dict]] = None

    async def _get_build_id(self) -> str:
        if self._build_id:
            return self._build_id

        response = await self.client.get(self.base_url)
        response.raise_for_status()
        html = response.text

        match = re.search(r'"buildId"\s*:\s*"([^"]+)"', html)
        if not match:
            raise ValueError("Could not extract buildId from book.uz")

        self._build_id = match.group(1)
        return self._build_id

    async def _fetch_next_data(self, path: str) -> dict:
        build_id = await self._get_build_id()
        url = f"{self.base_url}/_next/data/{build_id}/{path}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()

    async def _load_all_books(self) -> list[dict]:
        if self._cached_books is not None:
            return self._cached_books

        data = await self._fetch_next_data("uz.json")
        page_props = data.get("pageProps", {})

        books = []
        seen_ids = set()

        # Extract from collectionBooks
        collection_items = page_props.get("collectionBooks", {}).get("data", [])
        for item in collection_items:
            book_id = item.get("_id")
            if book_id and book_id not in seen_ids:
                seen_ids.add(book_id)
                books.append(item)

        # Extract from genres
        for genre in page_props.get("genres", []):
            for item in genre.get("books", []):
                book_id = item.get("_id")
                if book_id and book_id not in seen_ids:
                    seen_ids.add(book_id)
                    books.append(item)

        # Extract from categories
        for category in page_props.get("categories", []):
            for item in category.get("books", []):
                book_id = item.get("_id")
                if book_id and book_id not in seen_ids:
                    seen_ids.add(book_id)
                    books.append(item)

        self._cached_books = books
        return self._cached_books

    async def search(self, query: str, page: int = 1, limit: int = 20) -> list[ScrapedProduct]:
        try:
            all_books = await self._load_all_books()

            query_lower = query.lower()
            matched = []
            for item in all_books:
                name = (item.get("name") or "").lower()
                author_name = ""
                author = item.get("author")
                if isinstance(author, dict):
                    author_name = (author.get("fullName") or "").lower()

                if query_lower in name or query_lower in author_name:
                    product = self._parse_book(item)
                    if product:
                        matched.append(product)

            # If query is generic book term, return all books
            generic_terms = {"kitob", "книга", "book", "книги"}
            if not matched and query_lower in generic_terms:
                for item in all_books:
                    product = self._parse_book(item)
                    if product:
                        matched.append(product)

            start = (page - 1) * limit
            return matched[start:start + limit]

        except Exception:
            return []

    async def get_product(self, product_id: str) -> Optional[ScrapedProduct]:
        try:
            data = await self._fetch_next_data(f"uz/books/details/{product_id}.json")
            item = data.get("pageProps", {}).get("book", {})
            return self._parse_book(item) if item else None
        except Exception:
            return None

    async def get_categories(self) -> list[dict]:
        try:
            data = await self._fetch_next_data("uz.json")
            page_props = data.get("pageProps", {})
            categories = []
            for genre in page_props.get("genres", []):
                categories.append({
                    "id": genre.get("_id"),
                    "name": genre.get("name"),
                })
            return categories
        except Exception:
            return []

    def _parse_book(self, item: dict) -> Optional[ScrapedProduct]:
        try:
            book_id = str(item.get("_id", ""))
            if not book_id:
                return None

            name = item.get("name", "")
            if not name:
                return None

            price = item.get("bookPrice", 0)
            if not price:
                return None
            price = Decimal(str(price))

            original_price = None
            if item.get("hasDiscount") and item.get("discounts"):
                discounts = item["discounts"]
                if isinstance(discounts, list) and discounts:
                    old_price = discounts[0].get("oldPrice")
                    if old_price and old_price != item.get("bookPrice"):
                        original_price = Decimal(str(old_price))

            author = item.get("author")
            brand = None
            if isinstance(author, dict):
                brand = author.get("fullName")

            slug = item.get("link", "")
            product_url = f"{self.base_url}/uz/books/details/{slug}" if slug else f"{self.base_url}/uz/books/details/{book_id}"

            image_url = item.get("imgUrl")
            if image_url and not image_url.startswith("http"):
                image_url = f"{self._image_base}{image_url}"

            rating = None
            if item.get("rating"):
                rating = Decimal(str(item["rating"]))

            in_stock = True
            amount = item.get("amount")
            if amount is not None and amount <= 0:
                in_stock = False

            return ScrapedProduct(
                external_id=book_id,
                name=name,
                slug=slug,
                category="books",
                brand=brand,
                image_url=image_url,
                product_url=product_url,
                current_price=price,
                original_price=original_price,
                rating=rating,
                review_count=item.get("rateCount", 0) or 0,
                in_stock=in_stock,
            )

        except Exception:
            return None
