import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.scraper import get_scraper_for_url, ScraperNotFound
from app.db.models import Product, PriceHistory
from app.utilities.price_utils import PriceParseError

logger = logging.getLogger(__name__)


class ScrapeFailed(Exception):
    """Raised when a scraper returns invalid data."""

    pass


def check_price(db: Session, product: Product) -> Product | None:
    """Scrape a product page and persist the price to the database."""
    if not product or not product.id:
        logger.warning("Product is None or has no id, skipping check")
        return None

    try:
        scraper = get_scraper_for_url(product.url)
    except ScraperNotFound as e:
        logger.error("No scraper for product %s (%s): %s", product.id, product.url, e)
        return None

    logger.info("Starting price check for product %s: %s", product.id, product.url)

    try:
        scraped = scraper.scrape(product.url)
    except (TimeoutError, PriceParseError, ValueError) as e:
        logger.error(
            "Scrape failed for product %s (%s): %s", product.id, product.url, e
        )
        raise ScrapeFailed(str(e)) from e

    if scraped.price is None or scraped.price <= 0:
        logger.warning("Invalid price for product %s. Skipping.", product.id)
        return None

    product.title = scraped.title
    product.last_price = scraped.price
    product.last_checked = datetime.now()

    history_entry = PriceHistory(
        product_id=product.id,
        price=scraped.price,
        checked_at=product.last_checked,
    )

    try:
        db.add(history_entry)
        db.commit()
        db.refresh(product)
        logger.info(
            "Updated product %s — price: %.2f", product.id, scraped.price
        )
    except Exception:
        db.rollback()
        logger.error(
            "DB commit failed for product %s (%s)", product.id, product.url
        )
        raise

    return product

