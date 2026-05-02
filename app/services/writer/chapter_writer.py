from app.db.models.project import Project
from app.services.llm.base import BaseLLMClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import parse_json_maybe


class ChapterWriter:
    def __init__(self, llm_client: BaseLLMClient, prompt_loader: PromptLoader):
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def write(self, project: Project, chapter_plan: dict, context: dict) -> dict:
        system_prompt = self.prompt_loader.load("writer", "write_chapter.system.txt")
        template = self.prompt_loader.load("writer", "write_chapter.user.txt")
        user_prompt = template.format(project_title=project.title, chapter_plan=chapter_plan, context=context)
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.9,
            max_tokens=3500,
            response_format={"type": "json_object"},
        )
        data = parse_json_maybe(response.content, default={})
        return {
            "title": data.get("title") or chapter_plan.get("title") or f"第{chapter_plan.get('chapter_no', 0)}章",
            "content": data.get("content") or response.content,
            "summary": data.get("summary") or "",
        }
