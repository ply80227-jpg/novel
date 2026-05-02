from pydantic import BaseModel


class LLMGenerateResponse(BaseModel):
    content: str
    raw_response: dict
