from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import get_settings

settings = get_settings()

scheduler = BackgroundScheduler(timezone=settings.scheduler_timezone)
