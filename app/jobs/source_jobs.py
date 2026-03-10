import asyncio
from sqlalchemy.orm import Session

from app.core.db import SessionLocal
from app.services.scraping_service import ScrapingService
from app.services.source_item_service import SourceItemService
from app.services.source_run_service import SourceRunService
from app.services.source_service import SourceService
from app.repositories.source_repository import SourceRepository


async def run_active_sources() -> None:
    db: Session = SessionLocal()
    try:
        repo = SourceRepository(db)
        sources, *_ = repo.list(user_id='*__no_user__*')
        # Placeholder. Production implementation should iterate by query over active sources globally.
        _ = sources
    finally:
        db.close()
