from pydantic import BaseModel, Field, field_validator

from app.schemas.common import TimestampSchema


class ChapterGenerateRequest(BaseModel):
    project_id: int
    chapter_no: int


class ChapterRangeGenerateRequest(BaseModel):
    project_id: int
    start_chapter_no: int
    end_chapter_no: int


class ChapterReviseRequest(BaseModel):
    chapter_id: int = Field(ge=1)
    feedback: str

    @field_validator("feedback")
    @classmethod
    def feedback_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("请填写正式章节修订要求。")
        return cleaned


class ChapterAdoptAgentRequest(BaseModel):
    project_id: int = Field(ge=1)
    project_name: str
    chapter_no: int = Field(ge=1)
    feedback: str | None = None

    @field_validator("project_name")
    @classmethod
    def project_name_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Agent 项目名称不能为空。")
        return cleaned


class ChapterRead(TimestampSchema):
    id: int
    project_id: int
    chapter_no: int
    title: str
    chapter_plan_json: dict
    content: str
    summary: str
    status: str
    quality_score: float
    goal_score: float
    consistency_pass: bool


class ChapterDraftRequest(BaseModel):
    project_id: int
    chapter_no: int


class ChapterDraftReviseRequest(BaseModel):
    chapter_id: int = Field(ge=1)
    feedback: str

    @field_validator("feedback")
    @classmethod
    def feedback_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("请填写修订要求。")
        return cleaned


class ChapterApproveRequest(BaseModel):
    chapter_id: int = Field(ge=1)
