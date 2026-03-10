def normalize_search(q: str | None = None, search: str | None = None) -> str | None:
    value = q if q is not None else search
    return value.strip() if value else None
