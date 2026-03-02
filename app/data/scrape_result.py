from dataclasses import dataclass

@dataclass
class ScrapeResult:
    title: str | None
    price: float | None