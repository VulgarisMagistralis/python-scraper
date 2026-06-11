import logging
from datetime import datetime
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from app.db.models import Product, PriceHistory
from app.db import db as _db
from unittest.mock import patch

logger = logging.getLogger(__name__)


@pytest.fixture
def db_session():
    """In-memory sqlite session isolated per-test with automatic rollback."""
    engine = create_engine("sqlite:///:memory:")
    _db.Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()

    yield session

    session.close()


def add_product(session: Session, url: str, store: str = "amazon", title: str | None = None) -> Product:
    """Helper: create a product and return it."""
    p = Product(store=store, url=url, title=title or f"Product-{url}", last_price=None, last_checked=None)
    session.add(p)
    session.commit()
    session.refresh(p)
    return p


class TestCheckPriceSuccess:
    def test_check_price_updates_product(self, db_session):
        from app.services.check_price import check_price

        product = add_product(db_session, "https://www.amazon.com/dp/B08ABC123")

        scraped = Product(title="Test Title", last_price=49.99)

        with patch("app.services.check_price.get_scraper_for_url") as mock_get:
            mock_get.return_value.scrape.return_value = type("SR", (), {"title": "Test Title", "price": 49.99})()

            result = check_price(db_session, product)
            assert result.last_price == 49.99
            assert result.title == "Test Title"

    def test_check_price_records_history(self, db_session):
        from app.services.check_price import check_price

        product = add_product(db_session, "https://www.amazon.com/dp/B08ABC123")

        with patch("app.services.check_price.get_scraper_for_url") as mock_get:
            mock_get.return_value.scrape.return_value = type("SR", (), {"title": "T", "price": 9.99})()
            check_price(db_session, product)

        history = db_session.query(PriceHistory).filter_by(product_id=product.id).all()
        assert len(history) == 1
        assert history[0].price == 9.99


class TestCheckPriceEdgeCases:
    def test_check_price_none_product(self, db_session):
        from app.services.check_price import check_price

        result = check_price(db_session, None)
        assert result is None

    def test_check_price_zero_price_skipped(self, db_session):
        from app.services.check_price import check_price

        product = add_product(db_session, "https://www.amazon.com/dp/B08ABC123")

        with patch("app.services.check_price.get_scraper_for_url") as mock_get:
            mock_get.return_value.scrape.return_value = type("SR", (), {"title": "T", "price": 0.0})()
            result = check_price(db_session, product)

        assert result is None

    def test_check_price_negative_price_skipped(self, db_session):
        from app.services.check_price import check_price

        product = add_product(db_session, "https://www.amazon.com/dp/B08ABC123")

        with patch("app.services.check_price.get_scraper_for_url") as mock_get:
            mock_get.return_value.scrape.return_value = type("SR", (), {"title": "T", "price": -5.0})()
            result = check_price(db_session, product)

        assert result is None


class TestScrapFailedIsReraised:
    def test_scrape_exception_becomes_scrape_failed(self, db_session):
        from app.services.check_price import check_price, ScrapeFailed

        product = add_product(db_session, "https://www.amazon.com/dp/B08ABC123")

        with patch("app.services.check_price.get_scraper_for_url") as mock_get:
            mock_get.return_value.scrape.side_effect = TimeoutError("boom")

            with pytest.raises(ScrapeFailed):
                check_price(db_session, product)


class TestUnknownRetailer:
    def test_unknown_retailer_returns_none(self, db_session):
        from app.services.check_price import check_price
        from app.scraper import ScraperNotFound

        product = add_product(db_session, "https://www.unknown-site.com/item")
        with patch("app.services.check_price.get_scraper_for_url", side_effect=ScraperNotFound("nope")):
            result = check_price(db_session, product)

        assert result is None

