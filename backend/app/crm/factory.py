from app.config import get_settings
from app.crm.base import CRMAdapter
from app.crm.mock_crm import MockExcelCRMAdapter
from app.crm.real_stub import RealCRMAdapterStub


def get_crm_adapter() -> CRMAdapter:
    settings = get_settings()
    provider = settings.crm_provider.strip().lower()

    if provider == "real":
        return RealCRMAdapterStub()

    return MockExcelCRMAdapter()
