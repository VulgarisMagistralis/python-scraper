import logging
from playwright.sync_api import sync_playwright
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner
logger = logging.getLogger(__name__)

class EbayScraper(BaseScraper):
    name="ebay"
    def scrape(self,url:str) -> ScrapeResult:
       with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            page.wait_for_selector(".x-item-title__mainTitle")
            title = page.query_selector(".x-item-title__mainTitle").inner_text()
            price_text = page.query_selector(".x-price-primary span").inner_text()
            cleaned_number = price_cleaner(price_text=price_text)
            logger.info("Scraped price: %s", cleaned_number)
            browser.close()
            return ScrapeResult(title= title, price= cleaned_number)
