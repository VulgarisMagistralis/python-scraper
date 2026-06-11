import pytest


class TestExtractRetailerFromUrl:
    def test_amazon_com(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://www.amazon.com/dp/B08ABC") == "amazon"

    def test_amazon_co_uk(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://amazon.co.uk/ASIN") == "amazon"

    def test_ebay_com(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://www.ebay.com/itm/123") == "ebay"

    def test_walmart_com(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://walmart.com/ip/99") == "walmart"

    def test_bestbuy_com(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://www.bestbuy.com/site/x") == "bestbuy"

    def test_newegg_com(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://www.newegg.com/g-skill/p/123") == "newegg"

    def test_microcenter_com(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://microcenter.com/product/12345") == "microcenter"

    def test_http_scheme_works(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("http://amazon.com/dp/X") == "amazon"

    def test_mixed_caps_domain(self):
        from app.scraper import extract_retailer_from_url
        assert extract_retailer_from_url("https://WWW.AMAZON.COM/dp/1") == "amazon"

    def test_unsupported_domain_raises_value_error(self):
        from app.scraper import extract_retailer_from_url
        with pytest.raises(ValueError, match="Unsupported retailer"):
            extract_retailer_from_url("https://randomshop.com/item")


class TestGetScraperForUrl:
    def test_returns_correct_scraper_type(self):
        from app.scraper import get_scraper_for_url
        scraper = get_scraper_for_url("https://www.ebay.com/itm/123")
        assert type(scraper).__name__ == "EbayScraper"

    def test_raises_on_unknown_domain(self):
        from app.scraper import get_scraper_for_url, ScraperNotFound
        with pytest.raises(ScraperNotFound):
            get_scraper_for_url("https://nowhere.com/x")

