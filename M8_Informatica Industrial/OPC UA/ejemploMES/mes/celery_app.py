from celery import Celery

from .config import Settings

settings = Settings()
app = Celery("mes", broker=settings.redis_url, include=["mes.tasks"])
app.conf.update(
    task_default_queue="mes.cell",
    task_serializer="json",
    accept_content=["json"],
    task_ignore_result=True,
    broker_connection_retry_on_startup=True,
    broker_transport_options={"socket_connect_timeout": 5, "socket_timeout": 5},
    worker_prefetch_multiplier=1,
    task_acks_late=False,
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "poll-persisted-jobs": {
            "task": "mes.run_next",
            "schedule": settings.dispatch_interval,
            # Old ticks have no value: SQLite is the persistent queue.
            "options": {"expires": settings.dispatch_interval * 2},
        },
    },
)

