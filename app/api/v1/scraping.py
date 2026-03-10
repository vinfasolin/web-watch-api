from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.source_item import SourceItemOut
from app.services.scraping_service import ScrapingService
from app.services.source_item_service import SourceItemService
from app.services.source_run_service import SourceRunService
from app.services.source_service import SourceService

router = APIRouter()


@router.post('/sources/{source_id}/run')
async def run_source(source_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    source = SourceService(db).get(source_id, current_user.id)
    run_service = SourceRunService(db)
    item_service = SourceItemService(db)

    run = run_service.create(source.id, status='running')

    try:
        scraped_items = await ScrapingService().run(source)

        created_count = 0
        persisted = []

        for entry in scraped_items:
            item, created = item_service.create_if_new(
                source.id,
                entry['title'],
                entry['url'],
                entry.get('snippet'),
            )
            created_count += 1 if created else 0
            persisted.append(SourceItemOut.model_validate(item))

        run = run_service.update(
            run,
            status='success',
            items_found=created_count,
            message='Scraping completed',
        )

        source.last_status = 'success'
        db.add(source)
        db.commit()

        return {
            'ok': True,
            'runId': run.id,
            'itemsFound': created_count,
            'items': persisted,
        }

    except Exception as exc:
        run_service.update(run, status='error', message=str(exc))
        source.last_status = 'error'
        db.add(source)
        db.commit()

        raise HTTPException(
            status_code=502,
            detail={
                'ok': False,
                'error': 'SCRAPING_FAILED',
                'message': str(exc),
                'runId': run.id,
            },
        )