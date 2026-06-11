## Simple Scraper

Python web scraper using Playwright (Firefox) and FastAPI. Prices are persisted in PostgreSQL using SQLAlchemy ORM, with periodic monitoring and price-history visualisation.

### Supported retailers

* Amazon
* Best Buy
* eBay
* Micro Center
* Newegg
* Walmart

---

## Quick start

```bash
# 1. Create and activate a virtualenv
python -m venv scraperenv
source scraperenv/bin/activate        # Linux / macOS
scraperenv\Scripts\activate           # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright browser binaries (run once)
playwright install firefox

# 4. Configure environment
# Create .env with at least:
echo 'DATABASE_URL=postgresql+psycopg2://postgres:password@localhost/price_tracker' >> .env
```

### Run the server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API documentation is available at `http://localhost:8000/docs`.

---

## Environment variables

| Variable        | Default                                      | Description                          |
|-----------------|----------------------------------------------|--------------------------------------|
| `DATABASE_URL`  | `postgresql+psycopg2://localhost/price_tracker`| PostgreSQL connection string         |
| `SCRAPER_TIMEOUT` | `30`                                       | Request timeout in seconds per scraper |

---

## API endpoints

### Products

| Method | Path                        | Description                      |
|--------|-----------------------------|----------------------------------|
| POST   | `/products/`                | Register a new product URL      |
| GET    | `/products/`                | List all tracked products       |
| DELETE | `/products/{product_id}`    | Delete a product               |

### Price checks

| Method | Path                             | Description                                   |
|--------|----------------------------------|-----------------------------------------------|
| POST   | `/products/{product_id}/check`   | Scrape the product page and update its price  |

### History & plots

| Method | Path                                | Description                                   |
|--------|-------------------------------------|-----------------------------------------------|
| GET    | `/products/{product_id}/history`     | Return JSON list of historical prices         |
| GET    | `/products/{product_id}/plot`        | Generate a PNG price-history chart            |

---

## Architecture

```
app/
├── analytics/            price history queries + matplotlib plot generator
├── data/                 shared data classes (ScrapeResult)
├── db/                   SQLAlchemy engine, session, and models
├── log/                  centralised logger setup
├── routes/               FastAPI router for /products endpoints
├── scraper/              Playwright scrapers per retailer + registry
├── services/             business logic (check_price, periodic_update)
└── utilities/            helpers (price_cleaner)
```

* Each retailer gets its own `BaseScraper` subclass (`app/scraper/`).
* The registry (`app/scraper/__init__.py`) routes a URL to the correct scraper based on domain detection.
* A background task runs every **10 minutes** (`periodic_update.py`) and checks all tracked prices.

