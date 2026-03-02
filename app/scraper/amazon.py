import logging
from playwright.sync_api import sync_playwright
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner
logger = logging.getLogger(__name__)

class AmazonScraper(BaseScraper):
    name="amazon"
    def scrape(self,url:str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            page.wait_for_selector("#productTitle")
            title = page.query_selector("#productTitle").inner_text().strip()
            # Try several price selectors in order
            price_text = None
            selectors = [
                "span.a-price span.a-offscreen",
                "#priceblock_ourprice",
                "#priceblock_dealprice",
                "#price_inside_buybox"
            ]
            for sel in selectors:
                elem = page.query_selector(sel)
                if elem:
                    price_text = elem.inner_text().strip()
                    break

            if price_text is None:
                raise ValueError(f"Price not found for {url}")

            price = price_cleaner(price_text)
            logger.info("Scraped price: %s", price)
            browser.close()
            return ScrapeResult(title=title, price=price)