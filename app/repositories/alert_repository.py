from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert


class AlertRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, model: Alert) -> Alert:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def list(self, user_id: str):
        return list(self.db.scalars(select(Alert).where(Alert.user_id == user_id).order_by(Alert.created_at.desc())).all())

    def get_by_id(self, alert_id: str, user_id: str) -> Alert | None:
        return self.db.scalar(select(Alert).where(Alert.id == alert_id, Alert.user_id == user_id))

    def save(self, model: Alert) -> Alert:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def delete(self, model: Alert) -> None:
        self.db.delete(model)
        self.db.commit()
