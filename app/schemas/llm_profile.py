from datetime import datetime
import re

from pydantic import BaseModel, ConfigDict, field_validator


ALLOWED_PROVIDERS = {"deepseek", "openai_compatible"}


def clean_text_field(value: str) -> str:
    cleaned = re.sub(r"[\u0000-\u001f\u007f\u200b\u200c\u200d\ufeff]", "", str(value or ""))
    return cleaned.strip()


class LLMProfileFieldsMixin:
    @field_validator("name", "provider", "base_url", "model_name", "temperature", mode="before", check_fields=False)
    @classmethod
    def clean_string_fields(cls, value):
        return clean_text_field(value)

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, value: str) -> str:
        if value not in ALLOWED_PROVIDERS:
            raise ValueError(f"Unsupported provider: {value}")
        return value

    @field_validator("name", "base_url", "model_name", check_fields=False)
    @classmethod
    def require_non_empty(cls, value: str) -> str:
        if not value:
            raise ValueError("Field cannot be empty")
        return value


def mask_api_key(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:3]}****{value[-4:]}"


class LLMProfileCreate(LLMProfileFieldsMixin, BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    name: str
    provider: str = "deepseek"
    api_key: str = ""
    base_url: str
    model_name: str
    temperature: str = "0.7"
    max_tokens: int = 3000
    mock_llm: bool = False
    is_active: bool = False
    source_profile_id: int | None = None


class LLMProfileUpdate(LLMProfileFieldsMixin, BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    name: str
    provider: str = "deepseek"
    api_key: str | None = None
    base_url: str
    model_name: str
    temperature: str = "0.7"
    max_tokens: int = 3000
    mock_llm: bool = False
    is_active: bool = False


class LLMProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())

    id: int
    name: str
    provider: str
    base_url: str
    model_name: str
    temperature: str
    max_tokens: int
    mock_llm: bool
    is_active: bool
    has_api_key: bool
    api_key_masked: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, profile):
        return cls(
            id=profile.id,
            name=profile.name,
            provider=profile.provider,
            base_url=profile.base_url,
            model_name=profile.model_name,
            temperature=profile.temperature,
            max_tokens=profile.max_tokens,
            mock_llm=profile.mock_llm,
            is_active=profile.is_active,
            has_api_key=bool(profile.api_key),
            api_key_masked=mask_api_key(profile.api_key),
            created_at=profile.created_at,
            updated_at=profile.updated_at,
        )


class LLMProfileTestRequest(LLMProfileFieldsMixin, BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    provider: str = "deepseek"
    api_key: str = ""
    base_url: str
    model_name: str
    temperature: str = "0.7"
    max_tokens: int = 3000
    mock_llm: bool = False


class LLMProfileTestResult(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    ok: bool
    provider: str
    model_name: str
    base_url: str
    message: str


class LLMRoleBindingUpdate(BaseModel):
    outline: int | None = None
    writer: int | None = None
    reviewer: int | None = None
