import json
from pathlib import Path

from app.agents.planner_agent import PlannerAgent
from app.agents.reviewer_agent import ReviewerAgent
from app.agents.writer_agent import WriterAgent
from app.core.config import get_settings
from app.services.project_fs.file_manager import ProjectFileManager


class DirectorAgent:
    PROJECT_DOC_FILES = ("story_bible.md", "outline.md", "characters.md", "style_guide.md")

    def __init__(
        self,
        file_manager: ProjectFileManager,
        planner_agent: PlannerAgent,
        writer_agent: WriterAgent,
        reviewer_agent: ReviewerAgent,
    ) -> None:
        self.file_manager = file_manager
        self.planner_agent = planner_agent
        self.writer_agent = writer_agent
        self.reviewer_agent = reviewer_agent
        self.settings = get_settings()

    async def init_project(
        self,
        project_name: str,
        idea: str,
        genre: str | None = None,
        target_audience: str | None = None,
        style_hint: str | None = None,
    ) -> dict:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        self.file_manager.write_text(project_dir / "idea.txt", idea)
        docs = await self.planner_agent.generate_project_docs(idea, genre=genre, target_audience=target_audience, style_hint=style_hint)
        for filename, content in docs.items():
            self.file_manager.write_text(project_dir / filename, content)
        return {"project_dir": str(project_dir), "files": sorted(docs.keys()) + ["idea.txt"]}

    async def optimize_project_docs(self, project_name: str, rounds: int = 1) -> dict:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        idea_path = project_dir / "idea.txt"
        if not idea_path.exists():
            raise FileNotFoundError("idea.txt")
        idea = self.file_manager.read_text(idea_path)
        docs = self._load_project_docs(project_dir)
        missing = [filename for filename, content in docs.items() if not content.strip()]
        if missing:
            raise RuntimeError(f"Agent 项目文件不完整，缺少：{', '.join(missing)}")

        completed_rounds = []
        latest_review = None
        for round_no in range(1, max(1, rounds) + 1):
            latest_review = await self.planner_agent.review_project_docs(idea, docs)
            latest_review["raw_pass"] = bool(latest_review.get("pass"))
            latest_review["pass"] = self._project_docs_review_passes(latest_review)
            review_path = project_dir / "review_logs" / f"project_docs_review_{round_no}.json"
            self.file_manager.write_text(review_path, json.dumps(latest_review, ensure_ascii=False, indent=2))
            round_summary = {
                "round_no": round_no,
                "review_file": str(review_path.relative_to(project_dir)),
                "review_pass": bool(latest_review.get("pass")),
                "score": latest_review.get("score"),
            }
            completed_rounds.append(round_summary)
            if latest_review.get("pass"):
                break

            docs = await self.planner_agent.revise_project_docs(idea, docs, latest_review)
            version_dir = project_dir / "project_doc_versions" / f"round_{round_no:02d}"
            for filename, content in docs.items():
                self.file_manager.write_text(version_dir / filename, content)
                self.file_manager.write_text(project_dir / filename, content)

        return {
            "project_dir": str(project_dir),
            "rounds": completed_rounds,
            "review_pass": bool(latest_review.get("pass")) if latest_review else False,
            "final_score": latest_review.get("score") if latest_review else None,
            "files": list(self.PROJECT_DOC_FILES),
        }

    async def generate_chapter(self, project_name: str, chapter_no: int) -> dict:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        context = self._load_project_context(project_dir, chapter_no)
        draft = await self.writer_agent.write_draft(chapter_no, context)
        latest_content = draft
        draft_path = project_dir / "chapters" / f"chapter_{chapter_no:03d}_draft.md"
        self.file_manager.write_text(draft_path, draft)

        final_source = draft_path
        review_files = []
        latest_review = None
        rewrite_attempts = 0
        previous_review = None
        max_rewrite_attempts = max(0, self.settings.max_rewrite_attempts)
        for round_no in range(1, max_rewrite_attempts + 2):
            review = await self.reviewer_agent.review(chapter_no, context, latest_content)
            review["raw_pass"] = bool(review.get("pass"))
            review["pass"] = self._review_passes(review)
            if previous_review:
                review["convergence"] = self._measure_review_convergence(previous_review, review)
            latest_review = review
            review_path = project_dir / "review_logs" / f"chapter_{chapter_no:03d}_review_{round_no}.json"
            self.file_manager.write_text(review_path, json.dumps(review, ensure_ascii=False, indent=2))
            review_files.append(str(review_path.relative_to(project_dir)))
            if review.get("pass"):
                break
            if round_no > max_rewrite_attempts:
                break
            if previous_review and not self._review_shows_progress(previous_review, review):
                break
            rewrite_attempts += 1
            latest_content = await self.writer_agent.revise(chapter_no, context, latest_content, review)
            revision_path = project_dir / "chapters" / f"chapter_{chapter_no:03d}_rev{round_no}.md"
            self.file_manager.write_text(revision_path, latest_content)
            final_source = revision_path
            previous_review = review

        final_path = project_dir / "chapters" / f"chapter_{chapter_no:03d}_final.md"
        self.file_manager.write_text(final_path, latest_content)
        return {
            "project_dir": str(project_dir),
            "chapter_no": chapter_no,
            "status": "succeeded",
            "draft_file": str(draft_path.relative_to(project_dir)),
            "final_file": str(final_path.relative_to(project_dir)),
            "source_file": str(final_source.relative_to(project_dir)),
            "review_files": review_files,
            "review_pass": bool(latest_review.get("pass")) if latest_review else False,
            "final_score": latest_review.get("score") if latest_review else None,
            "final_ready": bool(latest_review.get("pass")) if latest_review else False,
            "rewrite_attempts": rewrite_attempts,
            "final_content_preview": latest_content[:300],
        }

    async def revise_chapter_with_feedback(
        self,
        project_name: str,
        chapter_no: int,
        feedback: str,
        base_file: str | None = None,
        review_file: str | None = None,
        run_review: bool = True,
    ) -> dict:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        context = self._load_project_context(project_dir, chapter_no)
        base_path = self._resolve_revision_base(project_dir, chapter_no, base_file)
        review = self._load_review(project_dir, review_file) if review_file else self._load_latest_review(project_dir, chapter_no)
        current_content = self.file_manager.read_text(base_path)
        revised = await self.writer_agent.revise_with_feedback(chapter_no, context, current_content, review, feedback)

        revision_path = self._next_user_revision_path(project_dir, chapter_no)
        self.file_manager.write_text(revision_path, revised)

        review_path = None
        if run_review:
            review = await self.reviewer_agent.review(chapter_no, context, revised)
            review["raw_pass"] = bool(review.get("pass"))
            review["pass"] = self._review_passes(review)
            review["review_target"] = str(revision_path.relative_to(project_dir))
            review_path = self._next_review_path(project_dir, chapter_no)
            self.file_manager.write_text(review_path, json.dumps(review, ensure_ascii=False, indent=2))

        final_path = project_dir / "chapters" / f"chapter_{chapter_no:03d}_final.md"
        self.file_manager.write_text(final_path, revised)
        return {
            "project_dir": str(project_dir),
            "chapter_no": chapter_no,
            "revision_file": str(revision_path.relative_to(project_dir)),
            "final_file": str(final_path.relative_to(project_dir)),
            "review_file": str(review_path.relative_to(project_dir)) if review_path else None,
            "review": review if run_review else None,
            "final_content": revised,
        }

    def list_project_files(self, project_name: str) -> list[str]:
        return self.file_manager.list_files(project_name)

    def reset_project(self, project_name: str) -> dict:
        return self.file_manager.reset_generated(project_name)

    def read_project_file(self, project_name: str, relative_path: str) -> dict:
        target = self.file_manager.resolve_project_file(project_name, relative_path)
        if not target.exists() or not target.is_file():
            raise FileNotFoundError(relative_path)
        return {"path": relative_path, "content": self.file_manager.read_text(target)}

    def get_chapter_details(self, project_name: str, chapter_no: int) -> dict:
        project_dir = self.file_manager.project_dir(project_name)
        chapter_prefix = f"chapter_{chapter_no:03d}"
        chapter_files = sorted(str(path.relative_to(project_dir)) for path in (project_dir / "chapters").glob(f"{chapter_prefix}*.md"))
        reviews = []
        for path in sorted((project_dir / "review_logs").glob(f"{chapter_prefix}_review_*.json")):
            reviews.append(
                {
                    "file": str(path.relative_to(project_dir)),
                    "content": json.loads(self.file_manager.read_text(path)),
                }
            )
        final_content = ""
        final_path = project_dir / "chapters" / f"{chapter_prefix}_final.md"
        if final_path.exists():
            final_content = self.file_manager.read_text(final_path)
        latest_review = reviews[-1]["content"] if reviews else {}
        return {
            "chapter_no": chapter_no,
            "chapter_files": chapter_files,
            "reviews": reviews,
            "final_content": final_content,
            "review_pass": bool(latest_review.get("pass")) if latest_review else False,
            "final_ready": bool(latest_review.get("pass")) if latest_review else False,
            "final_score": latest_review.get("score") if latest_review else None,
        }

    def _review_passes(self, review: dict) -> bool:
        if not review.get("raw_pass"):
            return False
        if int(review.get("score") or 0) < 80:
            return False

        dimensions = review.get("dimensions") or {}
        if int(dimensions.get("plot_consistency") or 0) < 75:
            return False
        if int(dimensions.get("ending_hook") or 0) < 70:
            return False

        for issue in review.get("issues") or []:
            if isinstance(issue, dict) and issue.get("severity") == "high":
                return False
        return True

    def _project_docs_review_passes(self, review: dict) -> bool:
        if not review.get("raw_pass"):
            return False
        if int(review.get("score") or 0) < 80:
            return False
        for issue in review.get("issues") or []:
            if isinstance(issue, dict) and issue.get("severity") == "high":
                return False
        return True

    def _measure_review_convergence(self, previous_review: dict, current_review: dict) -> dict[str, int]:
        previous_high = self._count_issues_by_severity(previous_review, "high")
        current_high = self._count_issues_by_severity(current_review, "high")
        previous_medium = self._count_issues_by_severity(previous_review, "medium")
        current_medium = self._count_issues_by_severity(current_review, "medium")
        return {
            "previous_high": previous_high,
            "current_high": current_high,
            "previous_medium_or_above": previous_high + previous_medium,
            "current_medium_or_above": current_high + current_medium,
            "score_delta": int(current_review.get("score") or 0) - int(previous_review.get("score") or 0),
        }

    def _review_shows_progress(self, previous_review: dict, current_review: dict) -> bool:
        previous_high = self._count_issues_by_severity(previous_review, "high")
        current_high = self._count_issues_by_severity(current_review, "high")
        if current_high < previous_high:
            return True

        previous_medium_or_above = previous_high + self._count_issues_by_severity(previous_review, "medium")
        current_medium_or_above = current_high + self._count_issues_by_severity(current_review, "medium")
        if current_medium_or_above < previous_medium_or_above:
            return True

        return int(current_review.get("score") or 0) > int(previous_review.get("score") or 0)

    def _count_issues_by_severity(self, review: dict, severity: str) -> int:
        count = 0
        for issue in review.get("issues") or []:
            if isinstance(issue, dict) and issue.get("severity") == severity:
                count += 1
        return count

    def _resolve_revision_base(self, project_dir: Path, chapter_no: int, base_file: str | None) -> Path:
        if base_file:
            target = self.file_manager.resolve_relative_file(project_dir, base_file)
            if not target.exists() or not target.is_file():
                raise FileNotFoundError(base_file)
            return target

        chapter_prefix = f"chapter_{chapter_no:03d}"
        candidates = [project_dir / "chapters" / f"{chapter_prefix}_final.md"]
        candidates.extend(sorted((project_dir / "chapters").glob(f"{chapter_prefix}_user_rev*.md"), reverse=True))
        candidates.extend(sorted((project_dir / "chapters").glob(f"{chapter_prefix}_rev*.md"), reverse=True))
        candidates.append(project_dir / "chapters" / f"{chapter_prefix}_draft.md")
        for path in candidates:
            if path.exists() and path.is_file():
                return path
        raise FileNotFoundError(f"No chapter content found for chapter {chapter_no}")

    def _load_review(self, project_dir: Path, review_file: str) -> dict:
        target = self.file_manager.resolve_relative_file(project_dir, review_file)
        if not target.exists() or not target.is_file():
            raise FileNotFoundError(review_file)
        return json.loads(self.file_manager.read_text(target))

    def _load_latest_review(self, project_dir: Path, chapter_no: int) -> dict | None:
        chapter_prefix = f"chapter_{chapter_no:03d}"
        paths = sorted((project_dir / "review_logs").glob(f"{chapter_prefix}_review_*.json"))
        if not paths:
            return None
        return json.loads(self.file_manager.read_text(paths[-1]))

    def _next_user_revision_path(self, project_dir: Path, chapter_no: int) -> Path:
        chapter_prefix = f"chapter_{chapter_no:03d}"
        existing = sorted((project_dir / "chapters").glob(f"{chapter_prefix}_user_rev*.md"))
        return project_dir / "chapters" / f"{chapter_prefix}_user_rev{len(existing) + 1}.md"

    def _next_review_path(self, project_dir: Path, chapter_no: int) -> Path:
        chapter_prefix = f"chapter_{chapter_no:03d}"
        existing = sorted((project_dir / "review_logs").glob(f"{chapter_prefix}_review_*.json"))
        return project_dir / "review_logs" / f"{chapter_prefix}_review_{len(existing) + 1}.json"

    def _load_project_context(self, project_dir: Path, chapter_no: int) -> dict[str, str]:
        context = {}
        for filename in ["idea.txt", "story_bible.md", "outline.md", "characters.md", "style_guide.md"]:
            path = project_dir / filename
            context[filename] = self.file_manager.read_text(path) if path.exists() else ""
        context["previous_chapters.md"] = self._load_previous_chapters(project_dir, chapter_no)
        context["recent_reviews.json"] = self._load_recent_reviews(project_dir, chapter_no)
        return context

    def _load_project_docs(self, project_dir: Path) -> dict[str, str]:
        return {
            filename: self.file_manager.read_text(project_dir / filename) if (project_dir / filename).exists() else ""
            for filename in self.PROJECT_DOC_FILES
        }

    def _load_previous_chapters(self, project_dir: Path, chapter_no: int, limit: int = 3, max_chars: int = 6000) -> str:
        chapters_dir = project_dir / "chapters"
        if not chapters_dir.exists():
            return ""

        sections = []
        previous_paths = [path for path in chapters_dir.glob("chapter_*_final.md") if self._extract_chapter_no(path) < chapter_no]
        for path in sorted(previous_paths)[-limit:]:
            content = self.file_manager.read_text(path).strip()
            if not content:
                continue
            sections.append(f"## {path.stem}\n\n{content[:max_chars]}")
        return "\n\n".join(sections)

    def _load_recent_reviews(self, project_dir: Path, chapter_no: int, limit: int = 3) -> str:
        review_dir = project_dir / "review_logs"
        if not review_dir.exists():
            return "[]"

        reviews = []
        previous_paths = [path for path in review_dir.glob("chapter_*_review_*.json") if self._extract_chapter_no(path) < chapter_no]
        for path in sorted(previous_paths)[-limit:]:
            try:
                review = json.loads(self.file_manager.read_text(path))
            except json.JSONDecodeError:
                continue
            reviews.append(
                {
                    "file": str(path.relative_to(project_dir)),
                    "pass": review.get("pass"),
                    "score": review.get("score"),
                    "issues": review.get("issues", []),
                    "revision_focus": review.get("revision_focus", []),
                }
            )
        return json.dumps(reviews, ensure_ascii=False, indent=2)

    def _extract_chapter_no(self, path: Path) -> int:
        try:
            return int(path.name.split("_")[1])
        except (IndexError, ValueError):
            return 0
