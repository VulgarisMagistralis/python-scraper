import pytest
from unittest.mock import patch


class TestPriceCleanerSuccess:
    def test_plain_dollars(self):
        from app.utilities.price_utils import price_cleaner
        assert price_cleaner("$49.99") == 49.99

    def test_pound_sterling(self):
        from app.utilities.price_utils import price_cleaner
        assert price_cleaner("£29.50") == 29.50

    def test_with_commas(self):
        from app.utilities.price_utils import price_cleaner
        assert price_cleaner("$1,299.00") == 1299.0

    def test_euro_format_with_spaces(self):
        from app.utilities.price_utils import price_cleaner
        assert price_cleaner("€  45.00") == 45.0

    def test_integer_price(self):
        from app.utilities.price_utils import price_cleaner
        assert price_cleaner("$10") == 10.0

    def test_already_clean(self):
        from app.utilities.price_utils import price_cleaner
        assert price_cleaner("9.99") == 9.99


class TestPriceCleanerEdgeCases:
    def test_empty_string_raises(self):
        from app.utilities.price_utils import price_cleaner, PriceParseError
        with pytest.raises(PriceParseError):
            price_cleaner("")

    def test_none_raises(self):
        from app.utilities.price_utils import price_cleaner, PriceParseError
        with pytest.raises(PriceParseError):
            price_cleaner(None)  # type: ignore

    def test_only_currency_symbol_raises(self):
        from app.utilities.price_utils import price_cleaner, PriceParseError
        with pytest.raises(PriceParseError):
            price_cleaner("$")

    def test_text_without_numbers_raises(self):
        from app.utilities.price_utils import price_cleaner, PriceParseError
        with pytest.raises(PriceParseError):
            price_cleaner("Free shipping!")

    def test_just_decimal_point_raises(self):
        from app.utilities.price_utils import price_cleaner, PriceParseError
        with pytest.raises(PriceParseError):
            price_cleaner(".")

