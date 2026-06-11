import logging
import threading
from fastapi_utils.tasks import repeat_every
from app.services.check_price import check_price, ScrapeFailed
from app.db.db import SessionLocal
from app.db.models import Product

logger = logging.getLogger(__name__)
price_check_lock = threading.Lock()
_stop_requested = False


@repeat_every(seconds=600)
async def price_check_task():
    global _stop_requested

    if _stop_requested:
        return

    logger.info("Starting periodic price checks")

    if not price_check_lock.acquire(blocking=False):
        logger.info("Previous check still running, skipping this cycle.")
        return

    product_ids = []
    db = SessionLocal()
    try:
        products = db.query(Product).all()
        product_ids = [p.id for p in products]
    except Exception as e:
        logger.error("Failed to fetch product IDs: %s", e)
    finally:
        db.close()

    try:
        for pid in product_ids:
            check_price_threadsafe(pid)
    except Exception as e:
        logger.error("Unexpected error in price check loop: %s", e)
    finally:
        price_check_lock.release()


def check_price_threadsafe(product_id: int) -> None:
    """Run a single price check in its own DB session (thread-safe)."""
    db = SessionLocal()
    try:
        product = db.get(Product, product_id)
        if product:
            check_price(db, product)
    except ScrapeFailed as e:
        logger.warning("Scrape failed for product %s: %s", product_id, e)
    except Exception as e:
        logger.error("Unexpected error checking product %s: %s", product_id, e)
    finally:
        db.close()


def stop_price_check_task() -> None:
    """Signal the periodic task to stop on shutdown."""
    global _stop_requested
    _stop_requested = True
    logger.info("Periodic price check task shutting down.")


