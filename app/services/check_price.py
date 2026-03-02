import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.scraper import get_scraper_for_url
from app.db.models import Product, PriceHistory
logger = logging.getLogger(__name__)

def check_price(db: Session, product: Product) -> Product | None:
    """_Calls the scraper. Processes data. Updates DB with product history._

    Args:
        db (Session): _Local Postgres_\n
        product (Product): _Currently tracked Product_

    Returns:
        Product|None: _If data can be turned into a Product otherwise None_
    """
    if not product:
        logger.warning("Product is None, skipping check")
        return None

    logger.info("Starting to check price")
    scraped = get_scraper_for_url(product.url).scrape(product.url)

    #? Should we skip on title-less data 
    if scraped.price is None: 
        logger.warning("Price is not available or couldn't be parsed. Skipping...")
        return
    product.title = scraped.title
    product.last_price = scraped.price
    product.last_checked = datetime.now()
    price_history_data = PriceHistory(product_id=product.id, price=product.last_price, checked_at=product.last_checked)
    try:
        db.add(price_history_data)
        db.commit()
        db.refresh(product)
        logger.info("Added price history entry: %s at %s", product.last_price, product.last_checked)        
    except Exception as e:
        db.rollback()
        logger.error("Failed to update DB for " + product.title)
        raise e
    return product