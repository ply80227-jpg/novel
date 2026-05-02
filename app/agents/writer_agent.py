from app.services.llm.deepseek_client import DeepSeekClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import parse_json_maybe


class WriterAgent:
    def __init__(self, llm_client: DeepSeekClient, prompt_loader: PromptLoader) -> None:
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def write_draft(self, chapter_no: int, project_context: dict[str, str]) -> str:
        system_prompt = self.prompt_loader.load("agent/writer", "write_chapter.system.txt")
        template = self.prompt_loader.load("agent/writer", "write_chapter.user.txt")
        user_prompt = template.format(chapter_no=chapter_no, project_context=project_context)
        response = await self.llm_client.generate(system_prompt=system_prompt, user_prompt=user_prompt, max_tokens=3500)
        return self._extract_markdown(response.content)

    async def revise(self, chapter_no: int, project_context: dict[str, str], chapter_content: str, review: dict) -> str:
        system_prompt = self.prompt_loader.load("agent/writer", "revise_chapter.system.txt")
        template = self.prompt_loader.load("agent/writer", "revise_chapter.user.txt")
        user_prompt = template.format(
            chapter_no=chapter_no,
            project_context=project_context,
            chapter_content=chapter_content,
            review_json=review,
        )
        response = await self.llm_client.generate(system_prompt=system_prompt, user_prompt=user_prompt, max_tokens=3500)
        return self._extract_markdown(response.content)

    async def revise_with_feedback(
        self,
        chapter_no: int,
        project_context: dict[str, str],
        chapter_content: str,
        review: dict | None,
        feedback: str,
    ) -> str:
        system_prompt = self.prompt_loader.load("agent/writer", "revise_chapter_with_feedback.system.txt")
        template = self.prompt_loader.load("agent/writer", "revise_chapter_with_feedback.user.txt")
        user_prompt = template.format(
            chapter_no=chapter_no,
            project_context=project_context,
            chapter_content=chapter_content,
            review_json=review or {},
            feedback=feedback,
        )
        response = await self.llm_client.generate(system_prompt=system_prompt, user_prompt=user_prompt, max_tokens=3500)
        return self._extract_markdown(response.content)

    def _extract_markdown(self, raw_content: str) -> str:
        data = parse_json_maybe(raw_content, default={})
        markdown = data.get("chapter_markdown")
        return markdown if isinstance(markdown, str) and markdown.strip() else raw_content
