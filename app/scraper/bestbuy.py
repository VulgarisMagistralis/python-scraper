import logging
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner, PriceParseError

logger = logging.getLogger(__name__)


class BestbuyScraper(BaseScraper):
    name = "bestbuy"

    def scrape(self, url: str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            try:
                context = browser.new_context(
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:148.0)"
                        " Gecko/20100101 Firefox/148.0"
                    ),
                    viewport={"width": 1280, "height": 800},
                )
                page = context.new_page()

                for attempt in range(3):
                    try:
                        page.goto(url, wait_until="domcontentloaded", timeout=30000)
                        break
                    except PwTimeout as e:
                        logger.warning(
                            "BestBuy attempt %d/3 failed for %s: %s",
                            attempt + 1,
                            url,
                            e,
                        )
                else:
                    raise TimeoutError(f"Failed to load BestBuy page after 3 attempts")

                page.wait_for_selector("h1.h4", timeout=15000)
                title_el = page.query_selector("h1.h4")
                title = title_el.inner_text().strip() if title_el else None

                price_contents = page.get_by_test_id(
                    "price-block-customer-price"
                ).all_text_contents()
                if not price_contents:
                    raise ValueError("Price element not found on BestBuy page")

                price = price_cleaner(price_contents[0])
            except PwTimeout as e:
                logger.error("Timeout scraping BestBuy URL %s: %s", url, e)
                raise TimeoutError(f"BestBuy scraper timed out for {url}") from e
            except PriceParseError as e:
                logger.error("Failed to parse price from BestBuy %s: %s", url, e)
                raise
            finally:
                browser.close()

            logger.info("Scraped BestBuy price %.2f for %s", price, title)
            return ScrapeResult(title=title, price=price)

