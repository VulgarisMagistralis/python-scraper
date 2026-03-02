from re import sub

def price_cleaner(price_text : str) -> float:
    """_Cleans price text extracted from website_

    Args:
        price_text (str): _description_

    Returns:
        float: _description_
    """
    cleaned = sub(r"[^\d.,]", "", price_text)
    cleaned = cleaned.replace(",", "")
    return float(cleaned)