from pydantic import BaseModel, field_validator

from app.schemas.common import TimestampSchema


class OutlineGenerateRequest(BaseModel):
    project_id: int


class OutlineReviseRequest(BaseModel):
    project_id: int
    feedback: str
    outline_id: int | None = None
    preserve_existing_chapters: bool = True

    @field_validator("feedback")
    @classmethod
    def feedback_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("请先填写总纲修改要求。")
        return cleaned


class OutlineRead(TimestampSchema):
    id: int
    project_id: int
    outline_json: dict
    version: int
