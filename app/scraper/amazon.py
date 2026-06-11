import logging
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner, PriceParseError

logger = logging.getLogger(__name__)


class AmazonScraper(BaseScraper):
    name = "amazon"

    def scrape(self, url: str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            try:
                page = browser.new_page()
                page.goto(url, timeout=30000, wait_until="domcontentloaded")
                page.wait_for_selector("#productTitle", timeout=15000)

                title_el = page.query_selector("#productTitle")
                title = title_el.inner_text().strip() if title_el else None

                price_selectors = [
                    "span.a-price span.a-offscreen",
                    "#priceblock_ourprice",
                    "#priceblock_dealprice",
                    "#price_inside_buybox",
                ]
                price_text = None
                for sel in price_selectors:
                    elem = page.query_selector(sel)
                    if elem:
                        price_text = elem.inner_text().strip()
                        break

                if not price_text:
                    raise ValueError(f"Price element not found on {url}")

                price = price_cleaner(price_text)
            except PwTimeout as e:
                logger.error("Timeout scraping Amazon URL %s: %s", url, e)
                raise TimeoutError(f"Amazon scraper timed out for {url}") from e
            except PriceParseError as e:
                logger.error("Failed to parse price from Amazon %s: %s", url, e)
                raise
            finally:
                browser.close()

            logger.info("Scraped Amazon price %.2f for %s", price, title)
            return ScrapeResult(title=title, price=price)