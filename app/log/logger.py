import logging

FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logger(level: int = logging.INFO) -> None:
    """Initialize root logger once. Call from main.py."""
    logging.basicConfig(level=level, format=FORMAT)