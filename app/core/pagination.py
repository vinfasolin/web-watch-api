from dataclasses import dataclass


@dataclass
class PaginationParams:
    take: int = 20
    cursor: str | None = None
    q: str | None = None


def normalize_take(take: int | None, limit: int | None = None, default: int = 20, maximum: int = 100) -> int:
    value = take or limit or default
    return max(1, min(value, maximum))
