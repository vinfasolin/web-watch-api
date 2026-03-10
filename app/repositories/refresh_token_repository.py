from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, model: RefreshToken) -> RefreshToken:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        return self.db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))

    def save(self, model: RefreshToken) -> RefreshToken:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model
