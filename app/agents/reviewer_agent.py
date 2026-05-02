from app.services.llm.deepseek_client import DeepSeekClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import coerce_bool, coerce_int, coerce_list, parse_json_maybe


class ReviewerAgent:
    DIMENSION_KEYS = (
        "plot_consistency",
        "character_consistency",
        "pace",
        "highlight_moments",
        "ending_hook",
        "prose",
    )

    def __init__(self, llm_client: DeepSeekClient, prompt_loader: PromptLoader) -> None:
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def review(self, chapter_no: int, project_context: dict[str, str], chapter_content: str) -> dict:
        system_prompt = self.prompt_loader.load("agent/reviewer", "review_chapter.system.txt")
        template = self.prompt_loader.load("agent/reviewer", "review_chapter.user.txt")
        user_prompt = template.format(chapter_no=chapter_no, project_context=project_context, chapter_content=chapter_content)
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format={"type": "json_object"},
            max_tokens=1600,
        )
        data = parse_json_maybe(response.content, default={})
        issues = self._normalize_issues(data.get("issues"))
        dimensions = self._normalize_dimensions(data.get("dimensions"))
        return {
            "pass": coerce_bool(data.get("pass")),
            "score": coerce_int(data.get("score")),
            "issues": issues,
            "suggestions": coerce_list(data.get("suggestions")),
            "dimensions": dimensions,
            "revision_focus": coerce_list(data.get("revision_focus")),
        }

    def _normalize_dimensions(self, raw_dimensions) -> dict[str, int]:
        raw_dimensions = raw_dimensions if isinstance(raw_dimensions, dict) else {}
        return {key: coerce_int(raw_dimensions.get(key)) for key in self.DIMENSION_KEYS}

    def _normalize_issues(self, raw_issues) -> list[dict[str, str]]:
        normalized = []
        for entry in coerce_list(raw_issues):
            issue = self._normalize_issue(entry)
            if issue:
                normalized.append(issue)
        return normalized

    def _normalize_issue(self, raw_issue) -> dict[str, str] | None:
        if isinstance(raw_issue, str):
            text = raw_issue.strip()
            if not text:
                return None
            return {
                "dimension": "general",
                "severity": "medium",
                "problem": text,
                "why_it_matters": "会影响章节阅读体验或后续修订稳定性。",
                "fix_action": text,
            }
        if not isinstance(raw_issue, dict):
            return None

        dimension = str(raw_issue.get("dimension") or raw_issue.get("type") or "general").strip() or "general"
        severity = self._normalize_severity(raw_issue.get("severity"))
        problem = str(raw_issue.get("problem") or raw_issue.get("message") or "").strip()
        if not problem:
            return None
        why_it_matters = str(raw_issue.get("why_it_matters") or raw_issue.get("why") or "会影响章节阅读体验或后续修订稳定性。").strip()
        fix_action = str(raw_issue.get("fix_action") or raw_issue.get("suggestion") or raw_issue.get("message") or problem).strip()
        return {
            "dimension": dimension,
            "severity": severity,
            "problem": problem,
            "why_it_matters": why_it_matters,
            "fix_action": fix_action,
        }

    def _normalize_severity(self, raw_severity) -> str:
        value = str(raw_severity or "medium").strip().lower()
        if value in {"critical", "high", "严重", "高"}:
            return "high"
        if value in {"low", "轻微", "低"}:
            return "low"
        return "medium"
