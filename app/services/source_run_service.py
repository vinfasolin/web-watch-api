from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.source_run import SourceRun
from app.repositories.source_run_repository import SourceRunRepository
from app.utils.ids import generate_id


class SourceRunService:
    def __init__(self, db: Session):
        self.repo = SourceRunRepository(db)

    def create(self, source_id: str, status: str = 'pending', items_found: int = 0, message: str | None = None):
        return self.repo.create(SourceRun(id=generate_id(), source_id=source_id, status=status, items_found=items_found, message=message))

    def update(self, run, **kwargs):
        for key, value in kwargs.items():
            setattr(run, key, value)
        return self.repo.save(run)

    def list(self, user_id: str, source_id: str | None = None):
        return self.repo.list(user_id=user_id, source_id=source_id)

    def get(self, run_id: str, user_id: str):
        run = self.repo.get_by_id(run_id, user_id)
        if not run:
            raise AppException(404, 'SOURCE_RUN_NOT_FOUND', 'Source run not found')
        return run
