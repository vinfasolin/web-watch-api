from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.common import MessageResponse
from app.schemas.source import SourceCreateRequest, SourceOut, SourceUpdateRequest
from app.services.source_service import SourceService

router = APIRouter()


@router.get('')
def list_sources(
    take: int = Query(default=20),
    cursor: str | None = None,
    q: str | None = None,
    active: bool | None = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, next_cursor, has_more, total_all, total_filtered = SourceService(db).list(current_user.id, take=take, cursor=cursor, q=q, active=active)
    return {'ok': True, 'items': [SourceOut.model_validate(x) for x in items], 'nextCursor': next_cursor, 'hasMore': has_more, 'totalAll': total_all, 'totalFiltered': total_filtered}


@router.post('', response_model=SourceOut)
def create_source(payload: SourceCreateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return SourceService(db).create(current_user.id, payload.model_dump(mode='json'))


@router.get('/{source_id}', response_model=SourceOut)
def get_source(source_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return SourceService(db).get(source_id, current_user.id)


@router.patch('/{source_id}', response_model=SourceOut)
def update_source(source_id: str, payload: SourceUpdateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = SourceService(db)
    source = service.get(source_id, current_user.id)
    return service.update(source, payload.model_dump(exclude_none=True, mode='json'))


@router.delete('/{source_id}', response_model=MessageResponse)
def delete_source(source_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = SourceService(db)
    source = service.get(source_id, current_user.id)
    service.delete(source)
    return {'ok': True, 'message': 'Source deleted'}
