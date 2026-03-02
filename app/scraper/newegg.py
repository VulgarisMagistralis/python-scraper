import logging
from playwright.sync_api import sync_playwright
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner
logger = logging.getLogger(__name__)

class NeweggScraper(BaseScraper):
    name="newegg"
    def scrape(self,url:str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            page.wait_for_selector("h1.product-title")
            title = page.query_selector("h1.product-title").inner_text()
            price_text = page.query_selector("li.price-current strong").inner_text()
            price = price_cleaner(price_text)
            logger.info("Scraped price: %s", price)
            browser.close()
            return ScrapeResult(title=title, price=price)
