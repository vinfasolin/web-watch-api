from app.core.config import get_settings
from app.core.scheduler import scheduler
from app.jobs.cleanup_jobs import cleanup_expired_records

settings = get_settings()


def register_jobs() -> None:
    if scheduler.get_job('cleanup-expired-records') is None:
        scheduler.add_job(cleanup_expired_records, 'interval', hours=12, id='cleanup-expired-records', replace_existing=True)

    if settings.scheduler_enabled and not scheduler.running:
        scheduler.start()
