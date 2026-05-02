from app.schemas.common import TimestampSchema


class MemoryRead(TimestampSchema):
    id: int
    project_id: int
    memory_type: str
    memory_key: str
    memory_json: dict
