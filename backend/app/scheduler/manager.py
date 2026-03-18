from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import get_settings
from app.scheduler.jobs import process_queue_window


settings = get_settings()
_scheduler: BackgroundScheduler | None = None


def start_scheduler() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        return

    _scheduler = BackgroundScheduler(timezone="UTC")
    trigger = IntervalTrigger(minutes=settings.scheduler_interval_minutes)
    _scheduler.add_job(
        process_queue_window,
        trigger=trigger,
        id="ai-search-queue-job",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    _scheduler.start()


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
    _scheduler = None
