# File: src/intelligent_alert_system/workers/celery_app.py

from celery import Celery
from celery.schedules import crontab
from datetime import timedelta
from src.intelligent_alert_system.core.config import settings

# --- (Req 3: Failure Handling) ---
# We use Redis as the "message broker". The API server will send a
# "task" message to Redis, and a Celery worker will pick it up.

broker_url = f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0"
result_backend = f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/1"

celery_app = Celery(
    "workers",
    broker=broker_url,
    backend=result_backend,
    # This tells Celery where to find our task functions
    include=["src.intelligent_alert_system.workers.tasks"]
)

# --- Celery Beat: Periodic Task Scheduler ---
celery_app.conf.beat_schedule = {
    'auto-close-job': {
        'task': 'run_auto_close_job',  # The name of the task in tasks.py
        'schedule': timedelta(minutes=5),  # Run every 5 minutes
        # You can use crontab for more complex schedules:
        # 'schedule': crontab(minute='*/5'),
    },
}
celery_app.conf.timezone = 'UTC'