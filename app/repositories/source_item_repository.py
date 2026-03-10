from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.source import Source
from app.models.source_item import SourceItem


class SourceItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_source_and_hash(self, source_id: str, content_hash: str) -> SourceItem | None:
        return self.db.scalar(select(SourceItem).where(SourceItem.source_id == source_id, SourceItem.content_hash == content_hash))

    def create(self, model: SourceItem) -> SourceItem:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def list(self, user_id: str, source_id: str | None = None, q: str | None = None, take: int = 20, cursor: str | None = None):
        base_stmt = select(SourceItem).join(Source, Source.id == SourceItem.source_id).where(Source.user_id == user_id)
        if source_id:
            base_stmt = base_stmt.where(SourceItem.source_id == source_id)
        if q:
            like = f'%{q}%'
            base_stmt = base_stmt.where(or_(SourceItem.title.ilike(like), SourceItem.snippet.ilike(like), SourceItem.url.ilike(like)))

        total_filtered = self.db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0
        total_all_stmt = select(SourceItem).join(Source, Source.id == SourceItem.source_id).where(Source.user_id == user_id)
        total_all = self.db.scalar(select(func.count()).select_from(total_all_stmt.subquery())) or 0

        ordered_stmt = base_stmt.order_by(SourceItem.created_at.desc(), SourceItem.id.desc())
        if cursor:
            ordered_stmt = ordered_stmt.where(SourceItem.id < cursor)
        items = list(self.db.scalars(ordered_stmt.limit(take + 1)).all())
        has_more = len(items) > take
        items = items[:take]
        next_cursor = items[-1].id if has_more and items else None
        return items, next_cursor, has_more, total_all, total_filtered

    def get_by_id(self, item_id: str, user_id: str) -> SourceItem | None:
        stmt = select(SourceItem).join(Source, Source.id == SourceItem.source_id).where(SourceItem.id == item_id, Source.user_id == user_id)
        return self.db.scalar(stmt)
