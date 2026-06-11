import logging
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner, PriceParseError

logger = logging.getLogger(__name__)


class EbayScraper(BaseScraper):
    name = "ebay"

    def scrape(self, url: str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            try:
                page = browser.new_page()
                page.goto(url, timeout=30000, wait_until="domcontentloaded")
                page.wait_for_selector(".x-item-title__mainTitle", timeout=15000)

                title_el = page.query_selector(".x-item-title__mainTitle")
                title = title_el.inner_text().strip() if title_el else None

                price_el = page.query_selector(".x-price-primary span")
                if not price_el:
                    raise ValueError(f"Price element not found on {url}")
                price = price_cleaner(price_el.inner_text())
            except PwTimeout as e:
                logger.error("Timeout scraping eBay URL %s: %s", url, e)
                raise TimeoutError(f"eBay scraper timed out for {url}") from e
            except PriceParseError as e:
                logger.error("Failed to parse price from eBay %s: %s", url, e)
                raise
            finally:
                browser.close()

            logger.info("Scraped eBay price %.2f for %s", price, title)
            return ScrapeResult(title=title, price=price)

