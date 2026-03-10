from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.source_run import SourceRunOut
from app.services.source_run_service import SourceRunService

router = APIRouter()


@router.get("")
def list_runs(source_id: str | None = None, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    runs = SourceRunService(db).list(user_id=current_user.id, source_id=source_id)
    return {"ok": True, "items": [SourceRunOut.model_validate(x) for x in runs]}


@router.get("/{run_id}", response_model=SourceRunOut)
def get_run(run_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return SourceRunService(db).get(run_id, current_user.id)