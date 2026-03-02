from urllib.parse import urlparse
from app.scraper.microcenter import MicrocenterScraper
from app.scraper.walmart import WalmartScraper
from app.scraper.bestbuy import BestbuyScraper
from app.scraper.amazon import AmazonScraper
from app.scraper.newegg import NeweggScraper
from app.scraper.ebay import EbayScraper

__SCRAPER_REGISTRY = {
    "ebay":EbayScraper(),
    "amazon": AmazonScraper(),
    "walmart": WalmartScraper(),
    "bestbuy": BestbuyScraper(),
    "newegg": NeweggScraper(),
    "microcenter": MicrocenterScraper(),
}

def get_scraper_for_url(url: str):    
    retailer = extract_retailer_from_url(url=url)    
    for known_domain, scraper in __SCRAPER_REGISTRY.items():
        if known_domain in retailer:
            return scraper

    raise ValueError("No scraper available for domain: %s",retailer)

def extract_retailer_from_url(url: str) -> str:
    domain = urlparse(url).netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

    for known_domain in __SCRAPER_REGISTRY.keys():
        if known_domain in domain:
            return known_domain.split(".")[0]

    raise ValueError("Unsupported retailer")