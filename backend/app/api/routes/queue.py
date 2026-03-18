from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.models.schemas import QueueTaskSummary, QueueTriggerResponse
from app.db.session import get_db
from app.queue.service import list_queue
from app.scheduler.jobs import process_queue_window


router = APIRouter(prefix="/queue", tags=["queue"])


@router.get("", response_model=list[QueueTaskSummary])
def get_queue_state(db: Session = Depends(get_db)) -> list[QueueTaskSummary]:
    tasks = list_queue(db)
    payload: list[QueueTaskSummary] = []
    for task in tasks:
        if task.order is None:
            continue
        payload.append(QueueTaskSummary(order=task.order, task=task))
    return payload


@router.post("/trigger", response_model=QueueTriggerResponse)
def trigger_queue_run() -> QueueTriggerResponse:
    summary = process_queue_window()
    return QueueTriggerResponse(
        processed_tasks=summary.processed_tasks,
        found=summary.found,
        not_found=summary.not_found,
        deferred_for_retry=summary.deferred_for_retry,
    )
