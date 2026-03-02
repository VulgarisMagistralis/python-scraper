from abc import abstractmethod, ABC
import logging
from shutil import which
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from app.log.logger import *
logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    name: str
    def _create_driver(self)-> webdriver.Firefox | None :
        """_Creates browser driver, for now, using only Firefox._

        Raises:
            RuntimeError: _description_

        Returns:
            webdriver.Firefox | None: _description_
        """
        options =  Options() 
        options.add_argument("--headless")
        options.set_preference("marionette.log.level", "Trace")
        service = Service(executable_path=which("geckodriver"), 
                        log_output="/tmp/geckodriver.log",
                        service_args=["--log", "trace"])
        try:
            driver = webdriver.Firefox(service=service, options=options)
            logger.info("Driver created successfully")
            return driver
        except Exception as e:
            logger.error("Failed to create driver")
            raise RuntimeError("Could not start Firefox driver") from e

    def get_title(self, url: str) -> str:
        raise NotImplementedError

    def get_price(self, url: str) -> float:
        raise NotImplementedError

    @abstractmethod
    def scrape(self, url: str) -> float:
        pass