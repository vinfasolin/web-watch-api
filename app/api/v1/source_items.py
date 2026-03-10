from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.source_item import SourceItemOut
from app.services.source_item_service import SourceItemService

router = APIRouter()


@router.get('')
def list_items(
    source_id: str | None = None,
    take: int = Query(default=20),
    cursor: str | None = None,
    q: str | None = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, next_cursor, has_more, total_all, total_filtered = SourceItemService(db).list(user_id=current_user.id, source_id=source_id, take=take, cursor=cursor, q=q)
    return {'ok': True, 'items': [SourceItemOut.model_validate(x) for x in items], 'nextCursor': next_cursor, 'hasMore': has_more, 'totalAll': total_all, 'totalFiltered': total_filtered}


@router.get('/{item_id}', response_model=SourceItemOut)
def get_item(item_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return SourceItemService(db).get(item_id, current_user.id)
