from pydantic import BaseModel, Field, field_validator, model_validator


MAX_RANGE_SIZE = 20


def _clean_text(value: str) -> str:
    return value.strip()


class AgentProjectNameMixin:
    @field_validator("project_name", mode="before", check_fields=False)
    @classmethod
    def project_name_must_not_be_blank(cls, value: str) -> str:
        cleaned = _clean_text(str(value or ""))
        if not cleaned:
            raise ValueError("项目名称不能为空。")
        return cleaned


class ChapterRangeMixin:
    @model_validator(mode="after")
    def validate_chapter_range(self):
        if self.end_chapter_no < self.start_chapter_no:
            raise ValueError("章节范围不合法。")
        if self.end_chapter_no - self.start_chapter_no + 1 > MAX_RANGE_SIZE:
            raise ValueError(f"一次最多处理 {MAX_RANGE_SIZE} 章。")
        return self


class AgentProjectInitRequest(AgentProjectNameMixin, BaseModel):
    project_name: str
    idea: str
    genre: str | None = None
    target_audience: str | None = None
    style_hint: str | None = None

    @field_validator("idea")
    @classmethod
    def idea_must_not_be_blank(cls, value: str) -> str:
        cleaned = _clean_text(value)
        if not cleaned:
            raise ValueError("创意简介不能为空。")
        return cleaned


class AgentChapterGenerateRequest(AgentProjectNameMixin, BaseModel):
    project_name: str
    chapter_no: int = Field(ge=1)


class AgentChapterRangeGenerateRequest(AgentProjectNameMixin, ChapterRangeMixin, BaseModel):
    project_name: str
    start_chapter_no: int = Field(ge=1)
    end_chapter_no: int = Field(ge=1)
    skip_existing: bool = True
    continue_on_error: bool = False
    auto_init: bool = True
    idea: str | None = None
    genre: str | None = None
    target_audience: str | None = None
    style_hint: str | None = None


class AgentChapterReviseRequest(AgentProjectNameMixin, BaseModel):
    project_name: str
    chapter_no: int = Field(ge=1)
    feedback: str
    base_file: str | None = None
    review_file: str | None = None
    run_review: bool = True

    @field_validator("feedback")
    @classmethod
    def feedback_must_not_be_blank(cls, value: str) -> str:
        cleaned = _clean_text(value)
        if not cleaned:
            raise ValueError("修订反馈不能为空。")
        return cleaned


class AgentChapterOptimizeRequest(AgentProjectNameMixin, BaseModel):
    project_name: str
    chapter_no: int = Field(ge=1)
    rounds: int = Field(default=5, ge=1, le=20)
    feedback: str | None = None
    base_file: str | None = None
    review_file: str | None = None
    skip_generate_if_missing: bool = False
    retries: int = Field(default=0, ge=0, le=5)


class AgentChapterOptimizeRangeRequest(AgentProjectNameMixin, ChapterRangeMixin, BaseModel):
    project_name: str
    start_chapter_no: int = Field(ge=1)
    end_chapter_no: int = Field(ge=1)
    rounds: int = Field(default=5, ge=1, le=20)
    feedback: str | None = None
    skip_generate_if_missing: bool = False
    continue_on_error: bool = False
    concurrency: int = Field(default=1, ge=1, le=8)
    retries: int = Field(default=0, ge=0, le=5)


class AgentPipelineRunRequest(AgentProjectNameMixin, ChapterRangeMixin, BaseModel):
    project_name: str
    idea: str
    start_chapter_no: int = Field(ge=1)
    end_chapter_no: int = Field(ge=1)
    genre: str | None = None
    target_audience: str | None = None
    style_hint: str | None = None
    optimize_project_docs: bool = True
    project_doc_rounds: int = Field(default=1, ge=1, le=3)
    rounds: int = Field(default=5, ge=1, le=20)
    feedback: str | None = None
    continue_on_error: bool = True
    concurrency: int = Field(default=1, ge=1, le=8)
    retries: int = Field(default=0, ge=0, le=5)

    @field_validator("idea")
    @classmethod
    def idea_must_not_be_blank(cls, value: str) -> str:
        cleaned = _clean_text(value)
        if not cleaned:
            raise ValueError("创意简介不能为空。")
        return cleaned


class AgentResumeRunRequest(AgentProjectNameMixin, BaseModel):
    project_name: str
    run_id: str
    rounds: int | None = Field(default=None, ge=1, le=20)
    feedback: str | None = None
    continue_on_error: bool = False
    concurrency: int | None = Field(default=None, ge=1, le=8)
    retries: int | None = Field(default=None, ge=0, le=5)

    @field_validator("run_id")
    @classmethod
    def run_id_must_not_be_blank(cls, value: str) -> str:
        cleaned = _clean_text(value)
        if not cleaned:
            raise ValueError("Run ID 不能为空。")
        return cleaned


class AgentFileReadResponse(BaseModel):
    path: str
    content: str


class AgentChapterDetailResponse(BaseModel):
    chapter_no: int
    chapter_files: list[str]
    reviews: list[dict]
    final_content: str
    review_pass: bool = False
    final_ready: bool = False
    final_score: int | None = None
