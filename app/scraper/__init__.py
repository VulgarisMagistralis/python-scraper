from urllib.parse import urlparse, ParseResult
from app.scraper.microcenter import MicrocenterScraper
from app.scraper.walmart import WalmartScraper
from app.scraper.bestbuy import BestbuyScraper
from app.scraper.amazon import AmazonScraper
from app.scraper.newegg import NeweggScraper
from app.scraper.ebay import EbayScraper
from app.scraper.base import BaseScraper
import logging

logger = logging.getLogger(__name__)

_SCRAPER_REGISTRY: dict[str, BaseScraper] = {
    "ebay": EbayScraper(),
    "amazon": AmazonScraper(),
    "walmart": WalmartScraper(),
    "bestbuy": BestbuyScraper(),
    "newegg": NeweggScraper(),
    "microcenter": MicrocenterScraper(),
}


class ScraperNotFound(Exception):
    """Raised when no scraper matches the given URL."""

    pass


def get_scraper_for_url(url: str) -> BaseScraper:
    try:
        retailer = extract_retailer_from_url(url=url)
    except ValueError as e:
        raise ScraperNotFound(str(e)) from e

    if retailer not in _SCRAPER_REGISTRY:
        raise ScraperNotFound(f"No scraper available for domain: {retailer}")
    return _SCRAPER_REGISTRY[retailer]


def extract_retailer_from_url(url: str) -> str:
    try:
        parsed: ParseResult = urlparse(url)
    except Exception as e:
        raise ValueError(f"Invalid URL: {url}") from e

    domain = parsed.netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

    for known_domain in _SCRAPER_REGISTRY.keys():
        if known_domain in domain:
            return known_domain

    raise ValueError(f"Unsupported retailer in URL: {url}")