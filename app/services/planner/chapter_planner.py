from app.db.models.outline import Outline
from app.db.models.project import Project
from app.services.llm.base import BaseLLMClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import parse_json_maybe


class ChapterPlanner:
    def __init__(self, llm_client: BaseLLMClient, prompt_loader: PromptLoader):
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def generate_plan(self, project: Project, outline: Outline, chapter_no: int) -> dict:
        system_prompt = self.prompt_loader.load("planner", "generate_chapter_plan.system.txt")
        template = self.prompt_loader.load("planner", "generate_chapter_plan.user.txt")
        user_prompt = template.format(
            title=project.title,
            genre=project.genre,
            target_audience=project.target_audience,
            style_prompt=project.style_prompt,
            core_selling_points=project.core_selling_points,
            chapter_no=chapter_no,
            outline_json=outline.outline_json,
        )
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=1800,
            response_format={"type": "json_object"},
        )
        return parse_json_maybe(response.content, default={"chapter_no": chapter_no, "title": f"第{chapter_no}章"})
