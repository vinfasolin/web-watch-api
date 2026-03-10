from pydantic import BaseModel


class MessageResponse(BaseModel):
    ok: bool = True
    message: str


class PaginatedResponse(BaseModel):
    ok: bool = True
    items: list
    nextCursor: str | None = None
    hasMore: bool = False
    totalAll: int = 0
    totalFiltered: int = 0
