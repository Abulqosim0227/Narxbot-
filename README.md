# NarxBot — Price Comparison Platform for Uzbekistan

Real-time price comparison across Uzbekistan's major online marketplaces. Scrapes **6 stores**, tracks **6,000+ products**, and delivers the cheapest prices via a **Telegram bot**, **Vue 3 web app**, and **FastAPI REST API**.

Powered by **Qwen 2.5 72B** for intelligent query parsing and **APScheduler** for automated scraping 4-6 times per day.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACES                       │
│                                                              │
│   Telegram Bot              Vue 3 Web App        REST API    │
│   (search, alerts)          (narxbot.vercel.app) (FastAPI)   │
└──────────┬─────────────────────┬──────────────────┬──────────┘
           │                     │                  │
           └─────────────────────┼──────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │    FastAPI Backend       │
                    │    JWT Auth + CORS       │
                    │    Rate Limiting         │
                    └────────────┬────────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                   │
     ┌────────▼────────┐ ┌──────▼──────┐  ┌────────▼────────┐
     │  Search Service  │ │ AI Service  │  │  Price Service   │
     │  (DB + Live)     │ │ (Qwen 2.5)  │  │  (History,       │
     │                  │ │             │  │   Alerts, Stats) │
     └────────┬────────┘ └─────────────┘  └─────────────────┘
              │
     ┌────────▼─────────────────────────────────────┐
     │              PostgreSQL Database               │
     │   products | price_history | users | alerts    │
     └────────▲──────────────────────────────────────┘
              │
     ┌────────┴─────────────────────────────────────┐
     │           Automated Scraper Pipeline           │
     │         APScheduler (4-6x per day)             │
     ├───────────┬───────────┬───────────┬───────────┤
     │  Uzum.uz  │ Asaxiy.uz │ Mediapark │ Texnomart │
     │  (API)    │  (HTML)   │  (API)    │  (API)    │
     ├───────────┴───────────┴───────────┴───────────┤
     │         OLX.uz (200+ queries)                  │
     │         Book.uz (catalog cache)                │
     └───────────────────────────────────────────────┘
```

## Features

### Price Comparison
- Scrapes **6 marketplaces**: Uzum, Asaxiy, Mediapark, Texnomart, OLX, Book.uz
- **6,000+ products** per scrape cycle (30 queries x 50 products x 4 stores)
- Automated scraping **4x/day** (API stores) + **2x/day** (OLX classifieds)
- Finds the **cheapest price** across all stores instantly
- Price history tracking with charts

### Telegram Bot
- Natural language search — type any product name
- AI-powered query parsing (understands "iPhone 15 5 mln gacha")
- Live search across Asaxiy, OLX, Book.uz in real-time
- Price comparison table showing best price per store
- Price drop alerts — get notified when price falls below target
- Favorites list
- Bilingual support (Uzbek / Russian)

### Web App (Vue 3)
- 9 product categories with quick access grid
- Search with filters (price range, category, brand, store)
- Sort by price, rating, or newest
- Product detail pages with 30-day price history charts
- Telegram Mini App integration
- Deployed on Vercel

### REST API
- Full product search with pagination and filtering
- Price history and statistics endpoints
- Telegram authentication (HMAC-SHA256 verified)
- JWT-based authorization
- Rate limiting (60 req/min)

---

## Marketplaces Covered

| Store | Method | Products | Frequency |
|---|---|---|---|
| **Uzum.uz** | JSON API | Electronics, appliances, clothing | 4x/day |
| **Asaxiy.uz** | HTML scraping | Electronics, appliances, furniture | 4x/day |
| **Mediapark.uz** | JSON API | Phones, laptops, TVs, appliances | 4x/day |
| **Texnomart.uz** | JSON API | Full electronics range | 4x/day |
| **OLX.uz** | Public API | Classifieds (200+ queries, 25 categories) | 2x/day |
| **Book.uz** | Next.js JSON | Books, textbooks | 4x/day |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | FastAPI, SQLAlchemy 2.0 (async), asyncpg, Pydantic v2 |
| **Database** | PostgreSQL 16 |
| **Cache** | Redis 7 |
| **Bot** | python-telegram-bot 20.7 |
| **Scheduler** | APScheduler (AsyncIOScheduler) |
| **Scraping** | httpx (async), BeautifulSoup4 + lxml |
| **AI** | Qwen 2.5 72B via OpenRouter API |
| **Frontend** | Vue 3, TypeScript, Tailwind CSS, Vite 5 |
| **Charts** | Chart.js + vue-chartjs |
| **Auth** | JWT (python-jose) + Telegram HMAC-SHA256 |
| **Rate Limiting** | slowapi |
| **Retry Logic** | tenacity (exponential backoff) |
| **Logging** | structlog |
| **Deployment** | Docker Compose, Vercel (frontend), ngrok |

---

## Project Structure

```
narxbot/
├── api/                          # FastAPI backend
│   ├── main.py                   # App entry, lifespan, CORS
│   ├── config.py                 # Pydantic Settings (.env)
│   ├── database.py               # SQLAlchemy async engine
│   ├── security.py               # JWT + Telegram auth
│   ├── dependencies.py           # Auth dependencies
│   ├── models/                   # ORM models
│   │   ├── store.py              # Store (marketplace)
│   │   ├── product.py            # Product listing
│   │   ├── price.py              # PriceHistory
│   │   └── user.py               # User, Favorites, Alerts
│   ├── routes/                   # API endpoints
│   │   ├── auth.py               # POST /auth/telegram
│   │   ├── search.py             # GET /search
│   │   └── products.py           # GET /products/{id}
│   ├── schemas/                  # Pydantic response models
│   │   ├── product.py
│   │   └── user.py
│   └── services/                 # Business logic
│       ├── search.py             # Product search (DB)
│       ├── price.py              # Price history & alerts
│       ├── ai.py                 # Qwen query parsing
│       └── olx.py                # Live OLX search
│
├── bot/                          # Telegram bot
│   ├── main.py                   # Bot entry + scheduler setup
│   ├── keyboards.py              # Inline/reply keyboards
│   └── handlers/
│       ├── search.py             # Search + live_search_all()
│       ├── alerts.py             # Price alert callbacks
│       └── notification_checker.py # Hourly alert check
│
├── scraper/                      # Scraping engine
│   ├── base.py                   # BaseScraper (abstract, retry)
│   ├── categories.py             # 30 priority queries + 25 categories
│   ├── scheduler.py              # Orchestrates all store scrapers
│   ├── olx_scraper.py            # OLX deep scraper (200+ queries)
│   ├── cleaner.py                # Deactivate old products
│   └── stores/
│       ├── uzum.py               # Uzum API scraper
│       ├── asaxiy.py             # Asaxiy HTML scraper
│       ├── mediapark.py          # Mediapark API scraper
│       ├── texnomart.py          # Texnomart API scraper
│       └── bookuz.py             # Book.uz scraper
│
├── webapp/                       # Vue 3 frontend
│   ├── src/
│   │   ├── components/           # CategoryGrid, ProductCard, SearchBar
│   │   └── views/                # Home, Search, Product, Favorites
│   ├── package.json
│   └── vercel.json               # Vercel deployment config
│
├── migrations/                   # Alembic DB migrations
├── docker-compose.yml            # Full stack (API + Bot + DB + Redis)
├── Dockerfile
├── requirements.txt
└── .env.example                  # Environment template
```

---

## Database Schema

```sql
stores          -- 6 marketplace records (Uzum, Asaxiy, Mediapark, Texnomart, OLX, Book.uz)
products        -- All scraped products (name, price, image, rating, stock, store_id)
price_history   -- Every price change recorded (enables price charts)
users           -- Telegram bot users (telegram_id, language, premium)
user_favorites  -- Saved products per user
price_alerts    -- Price drop notifications (target_price, is_triggered)
```

**Unique constraint**: `(store_id, external_id)` prevents duplicate product listings.

---

## How Search Works

```
User Query: "iPhone 15 arzon"
        │
        ▼
┌──────────────────────────┐
│  AI Query Parser         │
│  (Qwen 2.5 72B)         │
│  → product_name: iPhone  │
│  → category: phones      │
│  → brand: Apple          │
│  → max_price: null       │
└──────────┬───────────────┘
           │
     ┌─────┴──────┐
     │             │
     ▼             ▼
 Bot: Live     Webapp: DB
 Search        Search
 ┌─────────┐   ┌─────────────┐
 │ Asaxiy  │   │ SELECT *    │
 │ OLX     │   │ FROM prods  │
 │ Book.uz │   │ WHERE ILIKE │
 │ (real-  │   │ ORDER BY    │
 │  time)  │   │ price ASC   │
 └────┬────┘   └──────┬──────┘
      │               │
      └───────┬───────┘
              ▼
    ┌──────────────────┐
    │ Compare Prices   │
    │ Across All       │
    │ Stores           │
    │                  │
    │ Cheapest: Uzum   │
    │ 12,500,000 UZS   │
    └──────────────────┘
```

---

## Scraping Schedule

| Time | Task | Stores | Products |
|---|---|---|---|
| 00:00 | API scrape | Uzum, Asaxiy, Mediapark, Texnomart | ~6,000 |
| 03:00 | Cleanup | Deactivate old, validate OLX URLs | - |
| 06:00 | API scrape | Uzum, Asaxiy, Mediapark, Texnomart | ~6,000 |
| 06:30 | OLX deep scrape | OLX (200+ queries, 25 categories) | ~8,000 |
| 12:00 | API scrape | Uzum, Asaxiy, Mediapark, Texnomart | ~6,000 |
| 18:00 | API scrape | Uzum, Asaxiy, Mediapark, Texnomart | ~6,000 |
| 18:30 | OLX deep scrape | OLX (200+ queries, 25 categories) | ~8,000 |
| Every hour | Price alerts | Check all active alerts | - |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/telegram` | Authenticate via Telegram init data |
| GET | `/api/v1/search` | Search products (query, filters, sort, pagination) |
| GET | `/api/v1/search/stores` | List all marketplaces |
| GET | `/api/v1/products/{id}` | Get product details |
| GET | `/api/v1/products/{id}/history` | Price history (default 30 days) |
| GET | `/api/v1/products/{id}/stats` | Price statistics (min, max, avg) |

### Search Example

```bash
curl "http://localhost:8000/api/v1/search?q=iPhone&category=phones&sort_by=price_asc&per_page=20"
```

---

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 16
- Redis 7
- Node.js 18+ (for webapp)

### Setup

```bash
# Clone
git clone https://github.com/Abulqosim0227/Narxbot-.git
cd Narxbot-

# Python environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your credentials

# Start backend
uvicorn api.main:app --reload --port 8000

# Start bot (with scheduler)
python -m bot.main
```

### Docker (Full Stack)

```bash
docker-compose up -d
# Starts: API + Bot + PostgreSQL + Redis + Webapp
```

### Frontend

```bash
cd webapp
npm install
npm run dev
```

---

## Price Alert System

1. User clicks "Price Alert" on a product
2. Target price set to **10% below current price**
3. Hourly check: if `current_price <= target_price`
4. Telegram notification sent with new price + store link
5. Alert marked as triggered (one-time)

---

## AI Query Parsing

Uses **Qwen 2.5 72B** (via OpenRouter) to understand natural language:

```
Input:  "iPhone 15 5 milliondan arzon"
Output: {
  "product_name": "iPhone 15",
  "category": "phones",
  "brand": "Apple",
  "max_price": 5000000
}
```

Also expands abbreviated names:
- "Sony MX4" → "Sony WH-1000XM4"
- "MacBook M3" → "MacBook Pro M3"

---

## Product Categories

30 priority search queries covering:

| Category | Examples |
|---|---|
| Phones | iPhone, Samsung Galaxy, Xiaomi, Redmi, Poco, Huawei |
| Laptops | MacBook, Lenovo, HP, Dell, Asus, Acer |
| TVs | Samsung TV, LG TV, Xiaomi TV |
| Tablets | iPad, Samsung Tab |
| Audio | AirPods, JBL, naushnik, kolonka |
| Watches | Apple Watch, Samsung Watch |
| Gaming | PlayStation, PS5, Xbox, Nintendo |
| Appliances | konditsioner, muzlatgich, kir yuvish mashinasi |
| Cameras | fotoaparat, GoPro, dron |
| Books | kitob, darslik |

---

## Author

**Abulqosim Rafiqov**
- Email: rafiqovbulqosim@gmail.com
- GitHub: [@Abulqosim0227](https://github.com/Abulqosim0227)

---

## License

MIT License
