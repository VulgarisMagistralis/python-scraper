from selenium import webdriver
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service
import logging
from shutil import which
logging.basicConfig(level=logging.DEBUG)


# os.environ["MOZ_HEADLESS"] = "1"
# os.environ["MOZ_ENABLE_WAYLAND"] = "0"
# os.environ["MOZ_DISABLE_GPU"] = "1"
opts = FirefoxOptions()   
opts.binary_location = "/usr/bin/firefox"
# opts.add_argument("--headless")
# Enable Firefox logging to see what's actually failing
opts.set_preference("marionette.log.level", "Trace")

# Try with explicit service to capture more output
service = Service(executable_path=which("geckodriver"),
      
        log_output="/tmp/geckodriver.log" ,
        service_args=["--log", "trace"])

try:
    driver = webdriver.Firefox(service=service, options=opts)
    driver.get("https://ddg.gg")
    driver.quit()
except Exception as e:
    print(f"Error: {e}")
    print(f"Error type: {type(e)}")
