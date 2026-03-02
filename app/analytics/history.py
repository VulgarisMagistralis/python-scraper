import logging
from typing import List
from sqlalchemy.orm import Session
from app.db.models import PriceHistory
logger = logging.getLogger(__name__)


def get_price_history(db: Session, product_id: int) -> List[PriceHistory]:
    """_Retrieve all historical prices for a given product, sorted by checked_at ascending._
  
    Args:
        db (Session): _Local Postgres_\n
        product_id (int): _Product Id in DB, given by user_

    Returns:
        List[PriceHistory]: _List of all history data where dates and prices are not None_
    """
    return (
        db.query(PriceHistory)
        .filter(PriceHistory.product_id == product_id)
        .filter(PriceHistory.checked_at is not None)
        .filter(PriceHistory.price is not None)
        .order_by(PriceHistory.checked_at.asc())
        .all()
    )


def get_price_history_data(db: Session, product_id: int):
    """ _Returns JSON-friendly data: lists of dates and prices._

    Args:
        db (Session): _Local Postgres_\n
        product_id (int): _Product Id in DB, given by user_

    Raises:
        e: _description_

    Returns:
        _type_: _description_
    """
    try:
        history = get_price_history(db, product_id)
        dates=[]
        prices=[]
        for h in history:
            if h.checked_at is None or h.price is None:
                logger.warning("Data point is not consistent. Skipping...")
                continue
            dates.append(h.checked_at.isoformat())
            prices.append(h.price)
        return {"dates": dates, "prices": prices}
    except Exception as e:
        logger.error("Failed to get price history of Product: " + str(product_id))
        raise e

