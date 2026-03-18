from abc import ABC, abstractmethod

from app.db.models import OrderStatus


class CRMAdapter(ABC):
    @abstractmethod
    def upsert_task(self, order_id: str, status: OrderStatus, funeral_data: dict | None) -> None:
        raise NotImplementedError
