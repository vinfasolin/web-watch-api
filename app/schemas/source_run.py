from pydantic import BaseModel


class SourceRunOut(BaseModel):
    id: str
    source_id: str
    status: str
    items_found: int
    message: str | None = None

    model_config = {'from_attributes': True}
