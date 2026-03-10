from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.models.source import Source


class SourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, model: Source) -> Source:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def get_by_id(self, source_id: str, user_id: str) -> Source | None:
        return self.db.scalar(
            select(Source).where(Source.id == source_id, Source.user_id == user_id)
        )

    def list(
        self,
        user_id: str,
        q: str | None = None,
        active: bool | None = None,
        take: int = 20,
        cursor: str | None = None,
    ):
        base_stmt = select(Source).where(Source.user_id == user_id)

        if q:
            like = f"%{q}%"
            base_stmt = base_stmt.where(
                or_(
                    Source.name.ilike(like),
                    Source.url.ilike(like),
                    Source.notes.ilike(like),
                )
            )

        if active is not None:
            base_stmt = base_stmt.where(Source.is_active == active)

        ordered_stmt = base_stmt.order_by(Source.created_at.desc(), Source.id.desc())

        if cursor:
            cursor_created_at, cursor_id = self._parse_cursor(cursor)
            ordered_stmt = ordered_stmt.where(
                or_(
                    Source.created_at < cursor_created_at,
                    and_(
                        Source.created_at == cursor_created_at,
                        Source.id < cursor_id,
                    ),
                )
            )

        total_all = (
            self.db.scalar(
                select(func.count()).select_from(Source).where(Source.user_id == user_id)
            )
            or 0
        )

        total_filtered = (
            self.db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0
        )

        items = list(self.db.scalars(ordered_stmt.limit(take + 1)).all())
        has_more = len(items) > take
        items = items[:take]

        next_cursor = None
        if has_more and items:
            last_item = items[-1]
            next_cursor = self._build_cursor(last_item)

        return items, next_cursor, has_more, total_all, total_filtered

    def save(self, model: Source) -> Source:
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return model

    def delete(self, model: Source) -> None:
        self.db.delete(model)
        self.db.commit()

    def _build_cursor(self, model: Source) -> str:
        created_at = model.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        return f"{created_at.isoformat()}|{model.id}"

    def _parse_cursor(self, cursor: str) -> tuple[datetime, str]:
        try:
            raw_created_at, raw_id = cursor.split("|", 1)
            created_at = datetime.fromisoformat(raw_created_at)
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            return created_at, raw_id
        except Exception as exc:
            raise ValueError("Invalid cursor format") from exc