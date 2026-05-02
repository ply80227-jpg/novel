from pydantic import BaseModel, ConfigDict

from app.schemas.common import TimestampSchema


class ModelSettingUpdate(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    provider: str = "deepseek"
    model_name: str
    base_url: str
    temperature: str = "0.7"
    max_tokens: int = 3000
    mock_llm: bool = False


class ModelSettingRead(TimestampSchema):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())

    id: int
    provider: str
    model_name: str
    base_url: str
    temperature: str
    max_tokens: int
    mock_llm: bool
