import io
import logging
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse
from fastapi import APIRouter, Depends, HTTPException
from app.analytics.history import get_price_history_data
from app.scraper import extract_retailer_from_url
from app.analytics.plot import generate_plot
from app.services.check_price import check_price
from app.db.db import SessionLocal
from app.db.models import Product

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/products", tags=["products"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_product_or_404(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("")
def add_product(url: str, db: Session = Depends(get_db)):
    try:
        retailer = extract_retailer_from_url(url=url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    product = Product(store=retailer, url=url)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.post("/{product_id}/check")
def check(product_id: int, db: Session = Depends(get_db)):
    product = get_product_or_404(db, product_id)
    try:
        return check_price(db, product)
    except Exception:
        logger.exception("Price check failed for %s", product_id)
        raise HTTPException(status_code=500, detail="Price check failed")

@router.delete("/{product_id}")
def delete(product_id: int, db: Session=Depends(get_db)):
    product = get_product_or_404(db, product_id)
    db.delete(product)
    db.commit()

@router.get("")
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@router.get("/{product_id}/history")
def price_history(product_id: int, db: Session = Depends(get_db)):
    get_product_or_404(db, product_id)
    history = get_price_history_data(db, product_id)
    if not history:
        logger.error("Failed to get historical data of %s", product_id)
        raise HTTPException(status_code=404, detail="Product data not found")
    logger.debug(history)
    return history

@router.get("/{product_id}/plot")
def plot_history(product_id: int, db: Session = Depends(get_db)):
    get_product_or_404(db, product_id)
    data = get_price_history_data(db, product_id)
    image_bytes = generate_plot(data=data)   
    return StreamingResponse(
        io.BytesIO(image_bytes),
        media_type="image/png"
    )