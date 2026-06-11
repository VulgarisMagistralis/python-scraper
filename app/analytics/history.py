import logging
from typing import List
from sqlalchemy.orm import Session
from app.db.models import PriceHistory

logger = logging.getLogger(__name__)


def get_price_history(db: Session, product_id: int) -> List[PriceHistory]:
    """Retrieve all historical prices for a given product."""
    return (
        db.query(PriceHistory)
        .filter(PriceHistory.product_id == product_id)
        .order_by(PriceHistory.checked_at.asc())
        .all()
    )


def get_price_history_data(db: Session, product_id: int) -> dict:
    """Return JSON-friendly lists of dates and prices.

    Raises:
        Exception: Re-raises any database errors after logging.
    """
    try:
        history = get_price_history(db, product_id)
        dates = []
        prices = []
        for h in history:
            if h.checked_at is None or h.price is None:
                logger.warning(
                    "Incomplete price record %s skipped (null fields).", h.id
                )
                continue
            dates.append(h.checked_at.isoformat())
            prices.append(h.price)

        return {"dates": dates, "prices": prices}
    except Exception as e:
        logger.error("Failed to get price history for product %s: %s", product_id, e)
        raise


