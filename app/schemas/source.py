from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SourceCreateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    url: HttpUrl
    type: str = "page"
    scrape_mode: str = "static_html"
    selector: str | None = None
    schedule_minutes: int = Field(default=60, alias="scheduleMinutes")
    is_active: bool = Field(default=True, alias="isActive")
    notes: str | None = None


class SourceUpdateRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str | None = None
    url: HttpUrl | None = None
    type: str | None = None
    scrape_mode: str | None = None
    selector: str | None = None
    schedule_minutes: int | None = Field(default=None, alias="scheduleMinutes")
    is_active: bool | None = Field(default=None, alias="isActive")
    notes: str | None = None


class SourceOut(BaseModel):
    id: str
    user_id: str
    name: str
    url: str
    type: str
    scrape_mode: str
    selector: str | None = None
    schedule_minutes: int
    is_active: bool
    last_status: str | None = None
    notes: str | None = None

    model_config = {"from_attributes": True}