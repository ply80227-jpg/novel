from app.services.llm.base import BaseLLMClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import parse_json_maybe


class ChapterRewriter:
    def __init__(self, llm_client: BaseLLMClient, prompt_loader: PromptLoader):
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def rewrite(self, chapter_content: str, chapter_plan: dict, issues: list[str]) -> dict:
        system_prompt = self.prompt_loader.load("rewriter", "rewrite_fragment.system.txt")
        template = self.prompt_loader.load("rewriter", "rewrite_fragment.user.txt")
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=template.format(chapter_content=chapter_content, chapter_plan=chapter_plan, issues=issues),
            temperature=0.7,
            max_tokens=3200,
            response_format={"type": "json_object"},
        )
        data = parse_json_maybe(response.content, default={})
        return {
            "content": data.get("content") or chapter_content,
            "summary": data.get("summary") or "",
            "title": data.get("title") or chapter_plan.get("title") or "",
        }
