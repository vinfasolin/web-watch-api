from pydantic import BaseModel


class SourceItemOut(BaseModel):
    id: str
    source_id: str
    title: str
    url: str
    content_hash: str
    snippet: str | None = None
    is_new: bool

    model_config = {'from_attributes': True}
