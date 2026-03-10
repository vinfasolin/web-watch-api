from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.password_reset import PasswordReset


class PasswordResetRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, model: PasswordReset) -> PasswordReset:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def get_latest_for_user(self, user_id: str) -> PasswordReset | None:
        return self.db.scalar(select(PasswordReset).where(PasswordReset.user_id == user_id).order_by(PasswordReset.created_at.desc()))
