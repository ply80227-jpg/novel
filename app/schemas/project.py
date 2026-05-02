from pydantic import BaseModel

from app.schemas.common import TimestampSchema


class ProjectCreate(BaseModel):
    title: str
    genre: str
    target_audience: str
    style_prompt: str
    core_selling_points: str


class ProjectRead(TimestampSchema):
    id: int
    title: str
    genre: str
    target_audience: str
    style_prompt: str
    core_selling_points: str
    status: str
