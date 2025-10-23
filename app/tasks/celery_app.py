"""Celery application configuration"""

from celery import Celery
from celery.schedules import crontab
from app.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "merge_amazon",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.tasks.sync_tasks"]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    task_soft_time_limit=3000,  # 50 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Configure periodic tasks (Celery Beat)
if settings.SYNC_ENABLED:
    celery_app.conf.beat_schedule = {
        "daily-sync-all-users": {
            "task": "app.tasks.sync_tasks.scheduled_sync_all_users",
            "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
            "options": {"expires": 3600}
        },
    }

# Task routes (optional - for multiple queues)
celery_app.conf.task_routes = {
    "app.tasks.sync_tasks.*": {"queue": "sync"},
}

