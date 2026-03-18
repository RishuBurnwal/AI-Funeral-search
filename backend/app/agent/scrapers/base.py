from abc import ABC, abstractmethod

from app.db.models import Order


class BaseScraper(ABC):
    source_domain: str
    source_name: str

    @abstractmethod
    def search(self, order: Order) -> dict | None:
        raise NotImplementedError
