import io
import logging
from sqlalchemy.orm import Session
from typing import Any, Dict, Generator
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

def get_db() -> Generator[Session, None, None]:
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
def add_product(url: str, db: Session = Depends(get_db)) -> Any:
    try:
        retailer = extract_retailer_from_url(url=url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    existing = (
        db.query(Product).filter(Product.url == url).first()
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="This product URL is already tracked",
        )

    product = Product(store=retailer, url=url)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.post("/{product_id}/check")
def check(product_id: int, db: Session = Depends(get_db)) -> Any:
    product = get_product_or_404(db, product_id)
    try:
        return check_price(db, product)
    except Exception as e:
        logger.exception("Price check failed for product %s: %s", product_id, e)
        raise HTTPException(status_code=500, detail=f"Price check failed: {e}")

@router.delete("/{product_id}")
def delete(product_id: int, db: Session = Depends(get_db)) -> dict:
    product = get_product_or_404(db, product_id)
    db.delete(product)
    db.commit()
    return {"detail": "Product deleted"}

@router.get("", response_model=None)
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@router.get("/{product_id}/history")
def price_history(product_id: int, db: Session = Depends(get_db)) -> Dict[str, list[Any]]:
    get_product_or_404(db, product_id)
    try:
        history = get_price_history_data(db, product_id)
    except Exception as e:
        logger.exception("Failed to fetch history for product %s: %s", product_id, e)
        raise HTTPException(status_code=500, detail="Failed to retrieve history")

    if not history["dates"] and not history["prices"]:
        return {"detail": "No price history recorded yet", "dates": [], "prices": []}

    logger.debug("Returning price history for product %s", product_id)
    return history

@router.get("/{product_id}/plot")
def plot_history(product_id: int, db: Session = Depends(get_db)) -> StreamingResponse:
    get_product_or_404(db, product_id)

    try:
        data = get_price_history_data(db, product_id)
    except Exception as e:
        logger.exception("History fetch failed for product %s: %s", product_id, e)
        raise HTTPException(status_code=500, detail=f"Failed to generate plot: {e}")

    if not data["dates"] or not data["prices"]:
        raise HTTPException(
            status_code=404,
            detail="Not enough data points to generate a plot",
        )

    try:
        image_bytes = generate_plot(data=data)
    except Exception as e:
        logger.exception("Plot generation failed for product %s: %s", product_id, e)
        raise HTTPException(status_code=500, detail=f"Failed to generate plot: {e}")

    return StreamingResponse(
        io.BytesIO(image_bytes),
        media_type="image/png",
    )