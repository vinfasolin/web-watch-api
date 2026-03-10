from pydantic import BaseModel


class AlertCreateRequest(BaseModel):
    name: str
    rule_type: str = 'keyword'
    rule_value: str
    is_active: bool = True


class AlertUpdateRequest(BaseModel):
    name: str | None = None
    rule_type: str | None = None
    rule_value: str | None = None
    is_active: bool | None = None


class AlertOut(BaseModel):
    id: str
    user_id: str
    name: str
    rule_type: str
    rule_value: str
    is_active: bool

    model_config = {'from_attributes': True}
