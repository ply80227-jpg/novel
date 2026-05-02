from app.services.llm.deepseek_client import DeepSeekClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import coerce_bool, coerce_int, coerce_list, parse_json_maybe


class PlannerAgent:
    def __init__(self, llm_client: DeepSeekClient, prompt_loader: PromptLoader) -> None:
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def generate_project_docs(
        self,
        idea: str,
        genre: str | None = None,
        target_audience: str | None = None,
        style_hint: str | None = None,
    ) -> dict[str, str]:
        system_prompt = self.prompt_loader.load("agent/planner", "project_setup.system.txt")
        template = self.prompt_loader.load("agent/planner", "project_setup.user.txt")
        user_prompt = template.format(
            idea=idea,
            genre=genre or "未指定",
            target_audience=target_audience or "未指定",
            style_hint=style_hint or "未指定",
        )
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format={"type": "json_object"},
        )
        data = parse_json_maybe(response.content, default={})
        return {
            "story_bible.md": data.get("story_bible", "# Story Bible\n\n待补充"),
            "outline.md": data.get("outline", "# Outline\n\n待补充"),
            "characters.md": data.get("characters", "# Characters\n\n待补充"),
            "style_guide.md": data.get("style_guide", "# Style Guide\n\n待补充"),
        }

    async def review_project_docs(self, idea: str, docs: dict[str, str]) -> dict:
        system_prompt = self.prompt_loader.load("agent/planner", "review_project_docs.system.txt")
        template = self.prompt_loader.load("agent/planner", "review_project_docs.user.txt")
        user_prompt = template.format(idea=idea, docs=docs)
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format={"type": "json_object"},
            max_tokens=1800,
        )
        data = parse_json_maybe(response.content, default={})
        return {
            "pass": coerce_bool(data.get("pass")),
            "score": coerce_int(data.get("score")),
            "issues": coerce_list(data.get("issues")),
            "suggestions": coerce_list(data.get("suggestions")),
            "revision_focus": coerce_list(data.get("revision_focus")),
        }

    async def revise_project_docs(self, idea: str, docs: dict[str, str], review: dict) -> dict[str, str]:
        system_prompt = self.prompt_loader.load("agent/planner", "revise_project_docs.system.txt")
        template = self.prompt_loader.load("agent/planner", "revise_project_docs.user.txt")
        user_prompt = template.format(idea=idea, docs=docs, review=review)
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format={"type": "json_object"},
            max_tokens=5000,
        )
        data = parse_json_maybe(response.content, default={})
        return {
            "story_bible.md": data.get("story_bible") or docs.get("story_bible.md", ""),
            "outline.md": data.get("outline") or docs.get("outline.md", ""),
            "characters.md": data.get("characters") or docs.get("characters.md", ""),
            "style_guide.md": data.get("style_guide") or docs.get("style_guide.md", ""),
        }
