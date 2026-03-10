from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.source import Source
from app.repositories.source_repository import SourceRepository
from app.utils.ids import generate_id


class SourceService:
    def __init__(self, db: Session):
        self.repo = SourceRepository(db)

    def create(self, user_id: str, data: dict) -> Source:
        source = Source(id=generate_id(), user_id=user_id, **data)
        return self.repo.create(source)

    def get(self, source_id: str, user_id: str) -> Source:
        source = self.repo.get_by_id(source_id, user_id)
        if not source:
            raise AppException(404, 'SOURCE_NOT_FOUND', 'Source not found')
        return source

    def list(self, user_id: str, **kwargs):
        return self.repo.list(user_id=user_id, **kwargs)

    def update(self, source, data: dict):
        for key, value in data.items():
            setattr(source, key, value)
        return self.repo.save(source)

    def delete(self, source):
        self.repo.delete(source)
