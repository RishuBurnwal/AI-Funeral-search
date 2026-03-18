from app.crm.base import CRMAdapter
from app.db.models import OrderStatus


class RealCRMAdapterStub(CRMAdapter):
    """Placeholder for future real CRM API integration."""

    def upsert_task(self, order_id: str, status: OrderStatus, funeral_data: dict | None) -> None:
        # Intentionally left as a no-op until CRM vendor details are provided.
        return
