import logging
import time
import playwright
from playwright.sync_api import sync_playwright
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner
logger = logging.getLogger(__name__)

class BestbuyScraper(BaseScraper):
    name="bestbuy"
    def scrape(self,url:str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:148.0) Gecko/20100101 Firefox/148.0",
                viewport={"width": 1280, "height": 800},
            )
            page = context.new_page()
            for attempt in range(3):
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    break
                except playwright.sync_api.Error as e:
                    logger.warning("Attempt %d failed: %s", attempt+1, str(e))
                    time.sleep(2)
            else:
                raise RuntimeError("Failed to load page after 3 attempts")
            page.wait_for_selector("h1.h4 ")
            title = page.query_selector("h1.h4 ").inner_text()
            price_text = page.get_by_test_id("price-block-customer-price").all_text_contents()[0]
            price = price_cleaner(price_text)
            logger.info("Scraped price: %s", price)
            browser.close()
            return ScrapeResult(title=title, price=price)

