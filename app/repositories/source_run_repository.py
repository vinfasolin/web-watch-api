from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.source import Source
from app.models.source_run import SourceRun


class SourceRunRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, model: SourceRun) -> SourceRun:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def save(self, model: SourceRun) -> SourceRun:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def list(self, user_id: str, source_id: str | None = None):
        stmt = select(SourceRun).join(Source, Source.id == SourceRun.source_id).where(Source.user_id == user_id).order_by(SourceRun.created_at.desc())
        if source_id:
            stmt = stmt.where(SourceRun.source_id == source_id)
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, run_id: str, user_id: str) -> SourceRun | None:
        stmt = select(SourceRun).join(Source, Source.id == SourceRun.source_id).where(SourceRun.id == run_id, Source.user_id == user_id)
        return self.db.scalar(stmt)
