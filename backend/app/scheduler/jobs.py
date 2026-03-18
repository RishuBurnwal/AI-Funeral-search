from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from dataclasses import dataclass
import time

from sqlalchemy.orm import Session

from app.agent.orchestrator import SearchOrchestrator
from app.config import get_settings
from app.crm.factory import get_crm_adapter
from app.db.models import AISearchQueue, OrderStatus
from app.db.session import SessionLocal
from app.notifications.notifier import OperatorNotifier
from app.queue.service import (
    fetch_due_tasks,
    mark_done,
    mark_processing,
    mark_retryable_failure,
    retries_exhausted,
)


@dataclass
class QueueRunSummary:
    processed_tasks: int = 0
    found: int = 0
    not_found: int = 0
    deferred_for_retry: int = 0


settings = get_settings()
orchestrator = SearchOrchestrator()
crm = get_crm_adapter()
notifier = OperatorNotifier()


def _run_with_timeout(task_callable, timeout_seconds: int):
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(task_callable)
        return future.result(timeout=timeout_seconds)


def _record_failure(
    db: Session,
    task: AISearchQueue,
    reason: str,
    partial_data: dict | None,
) -> str:
    order = task.order
    mark_retryable_failure(task, reason)

    if retries_exhausted(task, settings.max_retries):
        order.status = OrderStatus.NOT_FOUND
        payload = {
            "status": OrderStatus.NOT_FOUND.value,
            "reason": reason,
            "funeral_data": partial_data,
        }
        mark_done(task, payload)
        crm.upsert_task(order.id, OrderStatus.NOT_FOUND, partial_data)
        notifier.notify_status_change(order, OrderStatus.NOT_FOUND, partial_data)
        return "not_found"

    order.status = OrderStatus.QUEUED
    return "retry"


def _process_task(db: Session, task: AISearchQueue) -> str:
    order = task.order
    if order is None:
        mark_retryable_failure(task, "Order reference missing")
        return "deferred"

    while True:
        mark_processing(task, order)
        db.commit()

        try:
            outcome = _run_with_timeout(
                lambda: orchestrator.search_funeral_event(order),
                settings.order_search_timeout_seconds,
            )
        except FutureTimeoutError:
            result = _record_failure(
                db,
                task,
                reason="AI search timed out",
                partial_data=None,
            )
            db.commit()
            if result == "retry":
                time.sleep(min(2 ** max(task.retry_count - 1, 0), 4))
                continue
            return "not_found"
        except Exception as exc:
            result = _record_failure(
                db,
                task,
                reason=f"AI search failed: {exc}",
                partial_data=None,
            )
            db.commit()
            if result == "retry":
                time.sleep(min(2 ** max(task.retry_count - 1, 0), 4))
                continue
            return "not_found"

        if outcome.get("found"):
            funeral_data = outcome.get("data")
            order.status = OrderStatus.FOUND
            mark_done(
                task,
                {
                    "status": OrderStatus.FOUND.value,
                    "funeral_data": funeral_data,
                },
            )
            crm.upsert_task(order.id, OrderStatus.FOUND, funeral_data)
            notifier.notify_status_change(order, OrderStatus.FOUND, funeral_data)
            return "found"

        result = _record_failure(
            db,
            task,
            reason="No reliable funeral match found",
            partial_data=outcome.get("data"),
        )
        db.commit()
        if result == "retry":
            time.sleep(min(2 ** max(task.retry_count - 1, 0), 4))
            continue

        return "not_found"


def process_queue_window() -> QueueRunSummary:
    summary = QueueRunSummary()

    with SessionLocal() as db:
        tasks = fetch_due_tasks(db, window_minutes=settings.scheduler_interval_minutes)

        for task in tasks:
            result = _process_task(db, task)
            db.commit()

            summary.processed_tasks += 1
            if result == "found":
                summary.found += 1
            elif result == "not_found":
                summary.not_found += 1
            else:
                summary.deferred_for_retry += 1

    return summary
