from app.core.constants import OUTLINE_VERSION
from app.db.models.project import Project
from app.repositories.outline_repo import OutlineRepository
from app.services.llm.base import BaseLLMClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import parse_json_maybe


class OutlineService:
    def __init__(self, llm_client: BaseLLMClient, prompt_loader: PromptLoader, outline_repo: OutlineRepository):
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader
        self.outline_repo = outline_repo

    async def generate(self, project: Project):
        system_prompt = self.prompt_loader.load("planner", "generate_outline.system.txt")
        template = self.prompt_loader.load("planner", "generate_outline.user.txt")
        user_prompt = template.format(
            title=project.title,
            genre=project.genre,
            target_audience=project.target_audience,
            style_prompt=project.style_prompt,
            core_selling_points=project.core_selling_points,
        )
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.8,
            max_tokens=2500,
            response_format={"type": "json_object"},
        )
        outline_json = parse_json_maybe(response.content, default={"raw_text": response.content})
        outline_json = self._attach_project_snapshot(project, outline_json)
        outline_json = await self._attach_review(project, outline_json)
        return self.outline_repo.create(project_id=project.id, outline_json=outline_json, version=OUTLINE_VERSION)

    async def revise(self, project: Project, current_outline: dict, feedback: str, preserve_existing_chapters: bool = True):
        system_prompt = self.prompt_loader.load("planner", "revise_outline.system.txt")
        template = self.prompt_loader.load("planner", "revise_outline.user.txt")
        user_prompt = template.format(
            title=project.title,
            genre=project.genre,
            target_audience=project.target_audience,
            style_prompt=project.style_prompt,
            core_selling_points=project.core_selling_points,
            current_outline=current_outline,
            feedback=feedback,
            preserve_existing_chapters="是" if preserve_existing_chapters else "否",
        )
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.7,
            max_tokens=3000,
            response_format={"type": "json_object"},
        )
        outline_json = parse_json_maybe(response.content, default={"raw_text": response.content})
        outline_json = self._attach_project_snapshot(project, outline_json)
        outline_json = await self._attach_review(project, outline_json)
        version = self.outline_repo.next_version(project.id)
        return self.outline_repo.create(project_id=project.id, outline_json=outline_json, version=version)

    async def _attach_review(self, project: Project, outline_json: dict) -> dict:
        outline_json = dict(outline_json)
        system_prompt = self.prompt_loader.load("planner", "review_outline.system.txt")
        template = self.prompt_loader.load("planner", "review_outline.user.txt")
        user_prompt = template.format(
            title=project.title,
            genre=project.genre,
            target_audience=project.target_audience,
            style_prompt=project.style_prompt,
            core_selling_points=project.core_selling_points,
            outline_json=outline_json,
        )
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=1800,
            response_format={"type": "json_object"},
        )
        review = parse_json_maybe(response.content, default={"raw_text": response.content})
        outline_json["outline_review"] = review
        outline_json["review_suggestions"] = review.get("suggestions", []) if isinstance(review, dict) else []
        return outline_json

    def _attach_project_snapshot(self, project: Project, outline_json: dict) -> dict:
        outline_json = dict(outline_json)
        outline_json["project_snapshot"] = {
            "id": project.id,
            "title": project.title,
            "genre": project.genre,
            "target_audience": project.target_audience,
            "style_prompt": project.style_prompt,
            "core_selling_points": project.core_selling_points,
        }
        return outline_json

    async def review_existing(self, project: Project, outline_id: int, outline_json: dict):
        outline_json = self._attach_project_snapshot(project, outline_json)
        reviewed = await self._attach_review(project, outline_json)
        return self.outline_repo.update_outline_json(outline_id, reviewed)
