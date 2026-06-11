import logging
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner, PriceParseError

logger = logging.getLogger(__name__)


class WalmartScraper(BaseScraper):
    name = "walmart"

    def scrape(self, url: str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            try:
                page = browser.new_page()
                page.goto(url, timeout=30000, wait_until="domcontentloaded")
                page.wait_for_selector("#main-title", timeout=15000)

                title_el = page.query_selector("#main-title")
                title = title_el.inner_text().strip() if title_el else None

                price_elements = page.get_by_test_id("click-to-call-button").all_inner_texts()
                if not price_elements:
                    price_elements = page.get_by_test_id("price-wrap").all_inner_texts()

                price_text = "".join(price_elements).strip()
                price = price_cleaner(price_text)
            except PwTimeout as e:
                logger.error("Timeout scraping Walmart URL %s: %s", url, e)
                raise TimeoutError(f"Walmart scraper timed out for {url}") from e
            except PriceParseError as e:
                logger.error("Failed to parse price from Walmart %s: %s", url, e)
                raise
            finally:
                browser.close()

            logger.info("Scraped Walmart price %.2f for %s", price, title)
            return ScrapeResult(title=title, price=price)

