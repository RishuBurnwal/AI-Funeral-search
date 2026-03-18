import os

import pytest
from fastapi.testclient import TestClient

# Force isolated test resources so pytest never mutates runtime data files.
os.environ["DATABASE_URL"] = "sqlite:///./test_funeral_ai.db"
os.environ["CRM_EXCEL_PATH"] = "backend/data/test_orders_demo.xlsx"
os.environ["NOTIFICATION_LOG_PATH"] = "backend/data/test_notifications.log"

from app.config import get_settings
from app.db.base import Base
from app.db.session import engine
from main import app


@pytest.fixture(autouse=True)
def reset_database_and_artifacts() -> None:
    settings = get_settings()

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    artifacts = [
        settings.resolve_path(settings.crm_excel_path),
        settings.resolve_path(settings.notification_log_path),
    ]
    for artifact in artifacts:
        if artifact.exists():
            artifact.unlink()

    yield

    Base.metadata.drop_all(bind=engine)
    for artifact in artifacts:
        if artifact.exists():
            artifact.unlink()


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client
