from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.db import get_db
from app.schemas.alert import AlertCreateRequest, AlertOut, AlertUpdateRequest
from app.schemas.common import MessageResponse
from app.services.alert_service import AlertService

router = APIRouter()


@router.get('')
def list_alerts(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    alerts = AlertService(db).list(current_user.id)
    return {'ok': True, 'items': [AlertOut.model_validate(x) for x in alerts]}


@router.post('', response_model=AlertOut)
def create_alert(payload: AlertCreateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return AlertService(db).create(current_user.id, payload.model_dump())


@router.patch('/{alert_id}', response_model=AlertOut)
def update_alert(alert_id: str, payload: AlertUpdateRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = AlertService(db)
    alert = service.get(alert_id, current_user.id)
    return service.update(alert, payload.model_dump(exclude_none=True))


@router.delete('/{alert_id}', response_model=MessageResponse)
def delete_alert(alert_id: str, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    service = AlertService(db)
    alert = service.get(alert_id, current_user.id)
    service.delete(alert)
    return {'ok': True, 'message': 'Alert deleted'}
