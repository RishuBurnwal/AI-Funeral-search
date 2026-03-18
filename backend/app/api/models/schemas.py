from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.db.models import LocationType, OrderStatus, QueueStatus


FUNERAL_LOCATION_TYPES = {LocationType.CHURCH, LocationType.FUNERAL_HOME}


class FuneralEventData(BaseModel):
    name: str
    source_link: str | None = None
    viewing_visitation: str | None = None
    funeral_memorial_service: str | None = None
    graveside_burial: str | None = None
    funeral_home_name: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    date_time: str | None = None
    notes: str | None = None


class OrderCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    city: str = Field(min_length=1, max_length=120)
    state: str = Field(min_length=1, max_length=40)
    zip: str = Field(min_length=1, max_length=20)
    phone: str = Field(min_length=1, max_length=50)
    location_type: LocationType
    funeral_home_name: str | None = Field(default=None, max_length=255)
    delivery_address: str | None = Field(default=None, max_length=255)

    @field_validator("first_name", "last_name", "city", "zip", "phone", mode="before")
    @classmethod
    def strip_fields(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.strip()

    @field_validator("state", mode="before")
    @classmethod
    def normalize_state(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) <= 2:
            return normalized.upper()
        return normalized

    @model_validator(mode="after")
    def validate_delivery_address_rules(self) -> "OrderCreate":
        if self.location_type not in FUNERAL_LOCATION_TYPES and not self.delivery_address:
            raise ValueError(
                "delivery_address is required unless location_type is Church or Funeral Home"
            )
        return self


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    first_name: str
    last_name: str
    city: str
    state: str
    zip: str
    phone: str
    location_type: LocationType
    funeral_home_name: str | None = None
    delivery_address: str | None = None
    status: OrderStatus
    created_at: datetime
    updated_at: datetime


class QueueTaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    order_id: str
    first_name: str
    last_name: str
    city: str
    state: str
    funeral_home_name: str | None = None
    retry_count: int
    status: QueueStatus
    result_json: dict | None = None
    last_error: str | None = None
    created_at: datetime
    updated_at: datetime
    processed_at: datetime | None = None


class QueueTaskSummary(BaseModel):
    order: OrderRead
    task: QueueTaskRead


class QueueTriggerResponse(BaseModel):
    processed_tasks: int
    found: int
    not_found: int
    deferred_for_retry: int


class HealthResponse(BaseModel):
    status: str
