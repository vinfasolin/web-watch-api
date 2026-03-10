from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.alert import Alert
from app.repositories.alert_repository import AlertRepository
from app.utils.ids import generate_id


class AlertService:
    def __init__(self, db: Session):
        self.repo = AlertRepository(db)

    def create(self, user_id: str, data: dict):
        return self.repo.create(Alert(id=generate_id(), user_id=user_id, **data))

    def list(self, user_id: str):
        return self.repo.list(user_id)

    def get(self, alert_id: str, user_id: str):
        alert = self.repo.get_by_id(alert_id, user_id)
        if not alert:
            raise AppException(404, 'ALERT_NOT_FOUND', 'Alert not found')
        return alert

    def update(self, alert, data: dict):
        for key, value in data.items():
            setattr(alert, key, value)
        return self.repo.save(alert)

    def delete(self, alert):
        self.repo.delete(alert)
