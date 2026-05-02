from app.core.constants import MEMORY_TYPE_CHAPTER
from app.services.llm.base import BaseLLMClient
from app.utils.json_utils import parse_json_maybe


class MemoryUpdater:
    def __init__(self, llm_client: BaseLLMClient):
        self.llm_client = llm_client

    async def build_memory(self, chapter_payload: dict) -> dict:
        system_prompt = "你是小说记忆整理器。请输出 JSON。"
        user_prompt = (
            "请提取以下章节的结构化记忆，字段包含 summary、character_updates、foreshadowing、timeline_events：\n"
            f"{chapter_payload}"
        )
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=1200,
            response_format={"type": "json_object"},
        )
        return parse_json_maybe(response.content, default={
            "summary": chapter_payload.get("summary", ""),
            "character_updates": [],
            "foreshadowing": [],
            "timeline_events": [],
        })
