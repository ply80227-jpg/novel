import time

from app.core.config import get_settings
from app.core.constants import CHAPTER_STATUS_COMPLETED, CHAPTER_STATUS_DRAFT, RUN_STATUS_FAILED, RUN_STATUS_SUCCESS
from app.core.logger import get_logger
from app.db.models.outline import Outline
from app.db.models.project import Project
from app.repositories.chapter_repo import ChapterRepository
from app.repositories.memory_repo import MemoryRepository
from app.repositories.run_log_repo import RunLogRepository
from app.services.memory.context_assembler import ContextAssembler
from app.services.memory.memory_updater import MemoryUpdater
from app.services.planner.chapter_planner import ChapterPlanner
from app.services.rewriter.chapter_rewriter import ChapterRewriter
from app.services.validator.validator_service import ValidatorService
from app.services.writer.chapter_writer import ChapterWriter


class NovelWorkflow:
    def __init__(
        self,
        chapter_planner: ChapterPlanner,
        context_assembler: ContextAssembler,
        chapter_writer: ChapterWriter,
        validator_service: ValidatorService,
        chapter_rewriter: ChapterRewriter,
        memory_updater: MemoryUpdater,
        chapter_repo: ChapterRepository,
        memory_repo: MemoryRepository,
        run_log_repo: RunLogRepository,
    ):
        self.chapter_planner = chapter_planner
        self.context_assembler = context_assembler
        self.chapter_writer = chapter_writer
        self.validator_service = validator_service
        self.chapter_rewriter = chapter_rewriter
        self.memory_updater = memory_updater
        self.chapter_repo = chapter_repo
        self.memory_repo = memory_repo
        self.run_log_repo = run_log_repo
        self.settings = get_settings()
        self.logger = get_logger(self.__class__.__name__)

    @property
    def db(self):
        return self.chapter_repo.db

    async def generate_chapter(self, project: Project, outline: Outline, chapter_no: int):
        self.logger.info("Workflow start")
        started_at = time.perf_counter()
        chapter_id = None
        try:
            chapter_plan = await self.chapter_planner.generate_plan(project, outline, chapter_no)
            context = self.context_assembler.assemble(project.id, outline.outline_json, chapter_plan)
            chapter_data = await self.chapter_writer.write(project, chapter_plan, context)
            validation_payload = {
                "project": {
                    "title": project.title,
                    "genre": project.genre,
                    "target_audience": project.target_audience,
                    "style_prompt": project.style_prompt,
                    "core_selling_points": project.core_selling_points,
                },
                "outline": outline.outline_json,
                "chapter_plan": chapter_plan,
                "chapter": chapter_data,
                "context": context,
            }
            validation = await self.validator_service.validate(validation_payload)
            rewrite_attempts = 0
            while not validation["passed"] and rewrite_attempts < self.settings.max_rewrite_attempts:
                rewrite_attempts += 1
                issues = (
                    validation["consistency"]["issues"]
                    + validation["quality"]["issues"]
                    + validation["goal"]["issues"]
                )
                chapter_data = await self.chapter_rewriter.rewrite(chapter_data["content"], chapter_plan, issues)
                validation_payload["chapter"] = chapter_data
                validation = await self.validator_service.validate(validation_payload)

            chapter = await self._store_chapter_bundle(
                project=project,
                chapter_no=chapter_no,
                chapter_plan=chapter_plan,
                chapter_data=chapter_data,
                validation=validation,
                rewrite_attempts=rewrite_attempts,
                status=CHAPTER_STATUS_COMPLETED,
                step_name="generate_chapter",
                input_payload={"project_id": project.id, "chapter_no": chapter_no},
                started_at=started_at,
            )
            chapter_id = chapter.id
            self.logger.info("Workflow end")
            return chapter
        except Exception as exc:
            self.db.rollback()
            self.run_log_repo.create(
                project_id=project.id,
                chapter_id=chapter_id,
                step_name="generate_chapter",
                input_payload={"project_id": project.id, "chapter_no": chapter_no},
                output_payload={"error": str(exc)},
                status=RUN_STATUS_FAILED,
                latency_ms=int((time.perf_counter() - started_at) * 1000),
            )
            raise

    async def generate_draft(self, project: Project, outline: Outline, chapter_no: int):
        self.logger.info("Workflow draft start")
        started_at = time.perf_counter()
        chapter_id = None
        try:
            chapter_plan = await self.chapter_planner.generate_plan(project, outline, chapter_no)
            context = self.context_assembler.assemble(project.id, outline.outline_json, chapter_plan)
            chapter_data = await self.chapter_writer.write(project, chapter_plan, context)
            validation_payload = {
                "project": {
                    "title": project.title,
                    "genre": project.genre,
                    "target_audience": project.target_audience,
                    "style_prompt": project.style_prompt,
                    "core_selling_points": project.core_selling_points,
                },
                "outline": outline.outline_json,
                "chapter_plan": chapter_plan,
                "chapter": chapter_data,
                "context": context,
            }
            validation = await self.validator_service.validate(validation_payload)
            rewrite_attempts = 0
            while not validation["passed"] and rewrite_attempts < self.settings.max_rewrite_attempts:
                rewrite_attempts += 1
                issues = (
                    validation["consistency"]["issues"]
                    + validation["quality"]["issues"]
                    + validation["goal"]["issues"]
                )
                chapter_data = await self.chapter_rewriter.rewrite(chapter_data["content"], chapter_plan, issues)
                validation_payload["chapter"] = chapter_data
                validation = await self.validator_service.validate(validation_payload)

            chapter = await self._store_chapter_bundle(
                project=project,
                chapter_no=chapter_no,
                chapter_plan=chapter_plan,
                chapter_data=chapter_data,
                validation=validation,
                rewrite_attempts=rewrite_attempts,
                status=CHAPTER_STATUS_DRAFT,
                step_name="generate_draft",
                input_payload={"project_id": project.id, "chapter_no": chapter_no},
                started_at=started_at,
            )
            chapter_id = chapter.id
            self.logger.info("Workflow draft end")
            return chapter
        except Exception as exc:
            self.db.rollback()
            self.run_log_repo.create(
                project_id=project.id,
                chapter_id=chapter_id,
                step_name="generate_draft",
                input_payload={"project_id": project.id, "chapter_no": chapter_no},
                output_payload={"error": str(exc)},
                status=RUN_STATUS_FAILED,
                latency_ms=int((time.perf_counter() - started_at) * 1000),
            )
            raise

    async def approve_chapter(self, chapter_id: int):
        self.logger.info("Workflow approve start")
        chapter = self.chapter_repo.get(chapter_id)
        if not chapter:
            raise ValueError("Chapter not found")
        if chapter.status != CHAPTER_STATUS_DRAFT:
            raise ValueError("Only draft chapters can be approved")
        chapter.status = CHAPTER_STATUS_COMPLETED
        self.db.commit()
        self.db.refresh(chapter)
        self.logger.info("Workflow approve end")
        return chapter

    async def revise_draft(self, project: Project, outline: Outline, chapter, feedback: str):
        self.logger.info("Workflow revise-draft start")
        started_at = time.perf_counter()
        try:
            chapter_plan = {
                **(chapter.chapter_plan_json or {}),
                "revision_feedback": feedback,
            }
            context = self.context_assembler.assemble(project.id, outline.outline_json, chapter_plan)
            issues = [feedback]
            chapter_data = await self.chapter_rewriter.rewrite(chapter.content, chapter_plan, issues)
            return await self._validate_and_store_chapter(
                project=project,
                outline=outline,
                chapter_no=chapter.chapter_no,
                chapter_plan=chapter_plan,
                chapter_data=chapter_data,
                context=context,
                status=CHAPTER_STATUS_DRAFT,
                step_name="revise_draft",
                input_payload={"project_id": project.id, "chapter_id": chapter.id, "feedback": feedback},
                started_at=started_at,
            )
        except Exception as exc:
            self.db.rollback()
            self.run_log_repo.create(
                project_id=project.id,
                chapter_id=chapter.id,
                step_name="revise_draft",
                input_payload={"project_id": project.id, "chapter_id": chapter.id, "feedback": feedback},
                output_payload={"error": str(exc)},
                status=RUN_STATUS_FAILED,
                latency_ms=int((time.perf_counter() - started_at) * 1000),
            )
            raise

    async def revise_chapter(self, project: Project, outline: Outline, chapter, feedback: str):
        self.logger.info("Workflow revise start")
        started_at = time.perf_counter()
        try:
            chapter_plan = {
                **(chapter.chapter_plan_json or {}),
                "revision_feedback": feedback,
            }
            context = self.context_assembler.assemble(project.id, outline.outline_json, chapter_plan)
            issues = [feedback]
            chapter_data = await self.chapter_rewriter.rewrite(chapter.content, chapter_plan, issues)
            return await self._validate_and_store_chapter(
                project=project,
                outline=outline,
                chapter_no=chapter.chapter_no,
                chapter_plan=chapter_plan,
                chapter_data=chapter_data,
                context=context,
                status=CHAPTER_STATUS_COMPLETED,
                step_name="revise_chapter",
                input_payload={"project_id": project.id, "chapter_id": chapter.id, "feedback": feedback},
                started_at=started_at,
            )
        except Exception as exc:
            self.db.rollback()
            self.run_log_repo.create(
                project_id=project.id,
                chapter_id=chapter.id,
                step_name="revise_chapter",
                input_payload={"project_id": project.id, "chapter_id": chapter.id, "feedback": feedback},
                output_payload={"error": str(exc)},
                status=RUN_STATUS_FAILED,
                latency_ms=int((time.perf_counter() - started_at) * 1000),
            )
            raise

    async def adopt_chapter_content(
        self,
        project: Project,
        outline: Outline,
        chapter_no: int,
        title: str,
        content: str,
        feedback: str | None = None,
        source: dict | None = None,
    ):
        self.logger.info("Workflow adopt start")
        started_at = time.perf_counter()
        chapter_id = None
        try:
            chapter_plan = await self.chapter_planner.generate_plan(project, outline, chapter_no)
            if feedback:
                chapter_plan = {**chapter_plan, "adoption_feedback": feedback}
            context = self.context_assembler.assemble(project.id, outline.outline_json, chapter_plan)
            chapter_data = {
                "title": title or chapter_plan.get("title") or f"第{chapter_no}章",
                "content": content,
                "summary": "采纳自 Agent 试写稿，已进入正式校验链路。",
            }
            chapter = await self._validate_and_store_chapter(
                project=project,
                outline=outline,
                chapter_no=chapter_no,
                chapter_plan={**chapter_plan, "adopted_from_agent": source or {}},
                chapter_data=chapter_data,
                context=context,
                status=CHAPTER_STATUS_COMPLETED,
                step_name="adopt_agent_chapter",
                input_payload={"project_id": project.id, "chapter_no": chapter_no, "feedback": feedback, "source": source or {}},
                started_at=started_at,
            )
            chapter_id = chapter.id
            return chapter
        except Exception as exc:
            self.db.rollback()
            self.run_log_repo.create(
                project_id=project.id,
                chapter_id=chapter_id,
                step_name="adopt_agent_chapter",
                input_payload={"project_id": project.id, "chapter_no": chapter_no, "feedback": feedback, "source": source or {}},
                output_payload={"error": str(exc)},
                status=RUN_STATUS_FAILED,
                latency_ms=int((time.perf_counter() - started_at) * 1000),
            )
            raise

    async def _validate_and_store_chapter(
        self,
        project: Project,
        outline: Outline,
        chapter_no: int,
        chapter_plan: dict,
        chapter_data: dict,
        context: dict,
        status: str,
        step_name: str,
        input_payload: dict,
        started_at: float,
    ):
        validation_payload = {
            "project": {
                "title": project.title,
                "genre": project.genre,
                "target_audience": project.target_audience,
                "style_prompt": project.style_prompt,
                "core_selling_points": project.core_selling_points,
            },
            "outline": outline.outline_json,
            "chapter_plan": chapter_plan,
            "chapter": chapter_data,
            "context": context,
        }
        validation = await self.validator_service.validate(validation_payload)
        rewrite_attempts = 0
        while not validation["passed"] and rewrite_attempts < self.settings.max_rewrite_attempts:
            rewrite_attempts += 1
            issues = validation["consistency"]["issues"] + validation["quality"]["issues"] + validation["goal"]["issues"]
            chapter_data = await self.chapter_rewriter.rewrite(chapter_data["content"], chapter_plan, issues)
            validation_payload["chapter"] = chapter_data
            validation = await self.validator_service.validate(validation_payload)

        return await self._store_chapter_bundle(
            project=project,
            chapter_no=chapter_no,
            chapter_plan=chapter_plan,
            chapter_data=chapter_data,
            validation=validation,
            rewrite_attempts=rewrite_attempts,
            status=status,
            step_name=step_name,
            input_payload=input_payload,
            started_at=started_at,
        )

    async def _store_chapter_bundle(
        self,
        project: Project,
        chapter_no: int,
        chapter_plan: dict,
        chapter_data: dict,
        validation: dict,
        rewrite_attempts: int,
        status: str,
        step_name: str,
        input_payload: dict,
        started_at: float,
    ):
        reviewed_plan = {
            **chapter_plan,
            "chapter_review": self._build_chapter_review(validation, rewrite_attempts),
        }
        chapter = self.chapter_repo.create(
            project_id=project.id,
            chapter_no=chapter_no,
            title=chapter_data["title"],
            chapter_plan_json=reviewed_plan,
            content=chapter_data["content"],
            summary=chapter_data["summary"],
            status=status,
            quality_score=validation["quality"]["score"],
            goal_score=validation["goal"]["score"],
            consistency_pass=validation["consistency"]["pass"],
            commit=False,
            refresh=False,
        )
        memory_json = await self.memory_updater.build_memory({**chapter_data, "chapter_no": chapter_no})
        self.memory_repo.create(
            project_id=project.id,
            memory_type="chapter",
            memory_key=f"chapter_{chapter_no}",
            memory_json=memory_json,
            commit=False,
            refresh=False,
        )
        self.run_log_repo.create(
            project_id=project.id,
            chapter_id=chapter.id,
            step_name=step_name,
            input_payload=input_payload,
            output_payload={
                "validation": validation,
                "rewrite_happened": rewrite_attempts > 0,
                "rewrite_attempts": rewrite_attempts,
                "chapter_id": chapter.id,
            },
            status=RUN_STATUS_SUCCESS,
            latency_ms=int((time.perf_counter() - started_at) * 1000),
            commit=False,
            refresh=False,
        )
        self.db.commit()
        self.db.refresh(chapter)
        return chapter

    def _build_chapter_review(self, validation: dict, rewrite_attempts: int) -> dict:
        consistency = validation.get("consistency", {})
        quality = validation.get("quality", {})
        goal = validation.get("goal", {})
        issues = []
        issues.extend({"type": "consistency", "severity": "high", "message": issue} for issue in consistency.get("issues", []))
        issues.extend({"type": "quality", "severity": "medium", "message": issue} for issue in quality.get("issues", []))
        issues.extend({"type": "goal", "severity": "medium", "message": issue} for issue in goal.get("issues", []))
        suggestions = []
        if not consistency.get("pass", False):
            suggestions.append("修复设定、人物动机或前文承接中的冲突。")
        if quality.get("score", 0) < self.settings.quality_threshold:
            suggestions.append("提升章节节奏、画面表现和可读性。")
        if goal.get("score", 0) < self.settings.goal_threshold:
            suggestions.append("强化本章目标、核心卖点和章末钩子。")
        return {
            "pass": validation.get("passed", False),
            "rewrite_happened": rewrite_attempts > 0,
            "rewrite_attempts": rewrite_attempts,
            "score": round((float(quality.get("score", 0)) + float(goal.get("score", 0))) / 2, 1),
            "dimensions": {
                "consistency_pass": consistency.get("pass", False),
                "quality_score": quality.get("score", 0),
                "goal_score": goal.get("score", 0),
            },
            "issues": issues,
            "suggestions": suggestions,
            "revision_focus": suggestions[:3],
        }
