import logging
import threading
from fastapi_utils.tasks import repeat_every
from fastapi.concurrency import run_in_threadpool
from app.services.check_price import check_price
from app.db.db import SessionLocal
from app.db.models import Product
logger = logging.getLogger(__name__)
price_check_lock = threading.Lock()

@repeat_every(seconds=600)
async def price_check_task():
    print("PRICE TASK STARTED")
    db = SessionLocal()
    logger.info("Starting periodic checks")
    if not price_check_lock.acquire(blocking=False):
        return

    try:
        product_ids = [p.id for p in db.query(Product.id).all()]
    except:
        logger.error("Failed to get list of products")
    finally:
        db.close()

    try:
        for pid in product_ids:
            await run_in_threadpool(check_price_threadsafe, pid)
    except:
        logger.error("Failed to run threadpool")
    finally:
        price_check_lock.release()

def check_price_threadsafe(product_id: int):
    try:
        db = SessionLocal()
        product = db.query(Product).get(product_id)
        if product:
            check_price(db, product)
    except:
        logger.error("Failed to check price od a product")
    finally:
        db.close()