from abc import abstractmethod, ABC
import logging
from app.data.scrape_result import ScrapeResult

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    name: str = "unknown"

    @abstractmethod
    def scrape(self, url: str) -> ScrapeResult:
        """Scrape a product page and return title + price."""
        ...