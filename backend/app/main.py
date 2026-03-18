from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect

from app.api.routes.health import router as health_router
from app.api.routes.orders import router as orders_router
from app.api.routes.queue import router as queue_router
from app.config import get_settings
from app.db.session import engine
from app.scheduler.manager import start_scheduler, stop_scheduler


settings = get_settings()


def ensure_schema_ready() -> None:
    inspector = inspect(engine)
    required_tables = {"orders", "ai_search_queue"}
    existing_tables = set(inspector.get_table_names())
    missing = required_tables - existing_tables

    if missing:
        missing_tables = ", ".join(sorted(missing))
        raise RuntimeError(
            "Database schema is not initialized. Missing tables: "
            f"{missing_tables}. Run 'python -m alembic upgrade head' before starting the API."
        )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_schema_ready()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

origins = [origin.strip() for origin in settings.allowed_origins.split(",") if origin.strip()]
if not origins:
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(orders_router, prefix=settings.api_prefix)
app.include_router(queue_router, prefix=settings.api_prefix)
