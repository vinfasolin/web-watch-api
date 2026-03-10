from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.source_item import SourceItem
from app.repositories.source_item_repository import SourceItemRepository
from app.utils.hashing import sha256_text
from app.utils.ids import generate_id


class SourceItemService:
    def __init__(self, db: Session):
        self.repo = SourceItemRepository(db)

    def create_if_new(self, source_id: str, title: str, url: str, snippet: str | None = None):
        content_hash = sha256_text(f'{title}|{url}')
        existing = self.repo.get_by_source_and_hash(source_id, content_hash)
        if existing:
            existing.is_new = False
            return existing, False
        item = SourceItem(id=generate_id(), source_id=source_id, title=title, url=url, snippet=snippet, content_hash=content_hash, is_new=True)
        return self.repo.create(item), True

    def list(self, user_id: str, **kwargs):
        return self.repo.list(user_id=user_id, **kwargs)

    def get(self, item_id: str, user_id: str):
        item = self.repo.get_by_id(item_id, user_id)
        if not item:
            raise AppException(404, 'SOURCE_ITEM_NOT_FOUND', 'Source item not found')
        return item
