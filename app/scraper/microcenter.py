import time
import logging
from playwright.sync_api import sync_playwright
from app.scraper.base import BaseScraper
from app.data.scrape_result import ScrapeResult
from app.utilities.price_utils import price_cleaner
logger = logging.getLogger(__name__)

class MicrocenterScraper(BaseScraper):
    name="microcenter"
    def scrape(self,url:str) -> ScrapeResult:
        with sync_playwright() as p:
            browser = p.firefox.launch(headless=True, slow_mo=50)
            page = browser.new_page()
            page.goto(url)            
            time.sleep(1) 
            title_selectors = [
                "h1[itemprop='name']",
                "span[data-name]"
            ]
            title = None
            for sel in title_selectors:
                try:
                    page.wait_for_selector(sel, timeout=5000)
                    el = page.query_selector(sel)
                    title = el.get_attribute("data-name") or el.inner_text().strip()
                    if title:
                        break
                except:
                    continue
            if not title:
                raise ValueError("Title not found on page")
            price_selectors = [
                "#pricing",
                "span[data-price]"
            ]
            price_text = None
            for sel in price_selectors:
                try:
                    page.wait_for_selector(sel, timeout=5000)
                    el = page.query_selector(sel)
                    price_text = el.get_attribute("content") or el.get_attribute("data-price")
                    if price_text:
                        break
                except:
                    continue
            if not price_text:
                raise ValueError("Price not found on page")

            price = price_cleaner(price_text)
            logger.info("Scraped price: %s", price)
            browser.close()
            return ScrapeResult(title=title, price=price)