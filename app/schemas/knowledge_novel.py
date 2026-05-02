from pydantic import BaseModel

from app.schemas.common import TimestampSchema


class KnowledgePathRequest(BaseModel):
    path: str


class KnowledgeScanItem(BaseModel):
    name: str
    path: str
    file_type: str
    size_bytes: int


class KnowledgeImportResult(BaseModel):
    imported_count: int
    skipped_count: int
    records: list["KnowledgeNovelRead"]


class KnowledgeNovelRead(TimestampSchema):
    id: int
    title: str
    author: str
    genre: str
    synopsis: str
    content: str
    tags_json: list
    source: str


KnowledgeImportResult.model_rebuild()
