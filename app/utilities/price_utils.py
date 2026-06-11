import logging
import re

logger = logging.getLogger(__name__)


class PriceParseError(Exception):
    """Raised when a price string cannot be parsed to a float."""

    pass


def price_cleaner(price_text: str) -> float:
    """Strip currency symbols and formatting, return a clean float.

    Returns 0.0 if parsing fails so scrapers don't crash mid-run.
    """
    if not price_text or not isinstance(price_text, str):
        logger.warning("price_cleaner received empty/invalid input: %r", price_text)
        raise PriceParseError(f"Cannot parse empty or non-string price: {price_text!r}")

    cleaned = re.sub(r"[^\d.]", "", price_text)
    if not cleaned or cleaned == ".":
        raise PriceParseError(f"Cannot extract digits from price text: {price_text!r}")

    try:
        return float(cleaned)
    except (ValueError, OverflowError) as e:
        raise PriceParseError(f"Malformed price value: {price_text!r}") from e