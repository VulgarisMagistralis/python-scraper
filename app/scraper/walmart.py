import logging
from playwright.sync_api import sync_playwright
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner
logger = logging.getLogger(__name__)

class WalmartScraper(BaseScraper):
    name="walmart"
    target_title_id="#main-title"
    target_price_test_id="price-wrap"
    def scrape(self,url:str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True)
            page = browser.new_page()
            page.goto(url)
            page.wait_for_selector(self.target_title_id)
            page.get_by_test_id
            title = page.query_selector(self.target_title_id).inner_text()
            price_text =''.join(page.get_by_test_id(self.target_price_test_id).all_inner_texts())
            price = price_cleaner(price_text)
            logger.info("Scraped price: %s", price)
            browser.close()
            return ScrapeResult(title=title, price=price)

