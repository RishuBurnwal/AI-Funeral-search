from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.db.models import AISearchQueue, LocationType, Order, OrderStatus, QueueStatus


FUNERAL_LOCATION_TYPES = {LocationType.CHURCH, LocationType.FUNERAL_HOME}


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def is_funeral_location(location_type: LocationType) -> bool:
    return location_type in FUNERAL_LOCATION_TYPES


def create_task_for_order(db: Session, order: Order) -> AISearchQueue:
    existing_task = db.query(AISearchQueue).filter(AISearchQueue.order_id == order.id).one_or_none()
    if existing_task:
        return existing_task

    task = AISearchQueue(
        order_id=order.id,
        first_name=order.first_name,
        last_name=order.last_name,
        city=order.city,
        state=order.state,
        funeral_home_name=order.funeral_home_name,
        retry_count=0,
        status=QueueStatus.PENDING,
    )
    order.status = OrderStatus.QUEUED
    db.add(task)
    return task


def fetch_due_tasks(db: Session, window_minutes: int) -> list[AISearchQueue]:
    window_start = utcnow() - timedelta(minutes=window_minutes)
    query = db.query(AISearchQueue).filter(
        AISearchQueue.created_at >= window_start,
        AISearchQueue.status.in_([QueueStatus.PENDING, QueueStatus.FAILED]),
    )

    if db.bind is not None and db.bind.dialect.name == "postgresql":
        query = query.with_for_update(skip_locked=True)

    return query.order_by(AISearchQueue.created_at.asc()).all()


def mark_processing(task: AISearchQueue, order: Order) -> None:
    task.status = QueueStatus.PROCESSING
    task.updated_at = utcnow()
    order.status = OrderStatus.SEARCHING


def mark_done(task: AISearchQueue, result_json: dict) -> None:
    task.status = QueueStatus.DONE
    task.result_json = result_json
    task.last_error = None
    now = utcnow()
    task.updated_at = now
    task.processed_at = now


def mark_retryable_failure(task: AISearchQueue, error_message: str) -> None:
    task.retry_count += 1
    task.last_error = error_message
    task.status = QueueStatus.FAILED
    task.updated_at = utcnow()


def retries_exhausted(task: AISearchQueue, max_retries: int) -> bool:
    return task.retry_count >= max_retries


def list_queue(db: Session) -> list[AISearchQueue]:
    return db.query(AISearchQueue).order_by(AISearchQueue.created_at.desc()).all()
