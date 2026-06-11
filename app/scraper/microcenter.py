import logging
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner, PriceParseError

logger = logging.getLogger(__name__)


class MicrocenterScraper(BaseScraper):
    name = "microcenter"

    def scrape(self, url: str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True, slow_mo=50)
            try:
                page = browser.new_page()
                page.goto(url, timeout=30000, wait_until="domcontentloaded")

                title_selectors = [
                    "h1[itemprop='name']",
                    "span[data-name]",
                ]
                title = None
                for selector in title_selectors:
                    try:
                        page.wait_for_selector(selector, timeout=5000)
                        element = page.query_selector(selector)
                        if element:
                            title = element.get_attribute("data-name") or element.inner_text().strip()
                            if title:
                                break
                    except PwTimeout:
                         continue

                if not title:
                    raise ValueError("Title not found on Microcenter page")

                price_selectors = [
                    "#pricing",
                    "span[data-price]",
                ]
                price_text = None
                for selector in price_selectors:
                    try:
                        page.wait_for_selector(selector, timeout=5000)
                        element = page.query_selector(selector)
                        if element:
                            price_text = (
                                element.get_attribute("content")
                                or element.get_attribute("data-price")
                            )
                            if price_text:
                                break
                    except PwTimeout:
                         continue

                if not price_text:
                    raise ValueError("Price not found on Microcenter page")

                price = price_cleaner(price_text)
            except PwTimeout as e:
                logger.error("Timeout scraping Microcenter URL %s: %s", url, e)
                raise TimeoutError(
                    f"Microcenter scraper timed out for {url}"
                ) from e
            except PriceParseError as e:
                logger.error("Failed to parse price from Microcenter %s: %s", url, e)
                raise
            finally:
                browser.close()

            logger.info("Scraped Microcenter price %.2f for %s", price, title)
            return ScrapeResult(title=title, price=price)