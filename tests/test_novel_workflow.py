import pytest
from sqlalchemy import select

from app.db.models.outline import Outline
from app.db.models.project import Project
from app.db.models.run_log import RunLog
from app.repositories.chapter_repo import ChapterRepository
from app.repositories.memory_repo import MemoryRepository
from app.repositories.run_log_repo import RunLogRepository
from app.services.memory.context_assembler import ContextAssembler
from app.services.memory.memory_updater import MemoryUpdater
from app.services.orchestrator.novel_workflow import NovelWorkflow
from app.services.planner.chapter_planner import ChapterPlanner
from app.services.rewriter.chapter_rewriter import ChapterRewriter
from app.services.validator.validator_service import ValidatorService
from app.services.writer.chapter_writer import ChapterWriter
from app.api.v1.chapters import _chapter_to_markdown, _safe_filename


class FakeChapterPlanner(ChapterPlanner):
    def __init__(self):
        pass

    async def generate_plan(self, project, outline, chapter_no):
        return {"chapter_no": chapter_no, "title": f"第{chapter_no}章", "goal": "推进主线", "scenes": []}


class FakeWriter(ChapterWriter):
    def __init__(self):
        pass

    async def write(self, project, chapter_plan, context):
        return {"title": chapter_plan["title"], "summary": "本章摘要", "content": "正文内容"}


class FakeValidatorService(ValidatorService):
    def __init__(self):
        self.calls = 0
        self.settings = type("S", (), {"quality_threshold": 80, "goal_threshold": 85})

    async def validate(self, payload):
        self.calls += 1
        if self.calls == 1:
            return {
                "passed": False,
                "consistency": {"pass": False, "issues": ["设定冲突"]},
                "quality": {"score": 70, "issues": ["节奏慢"]},
                "goal": {"score": 60, "issues": ["卖点弱"]},
            }
        return {
            "passed": True,
            "consistency": {"pass": True, "issues": []},
            "quality": {"score": 85, "issues": []},
            "goal": {"score": 90, "issues": []},
        }


class FakeRewriter(ChapterRewriter):
    def __init__(self):
        pass

    async def rewrite(self, chapter_content, chapter_plan, issues):
        return {"title": chapter_plan["title"], "summary": "重写摘要", "content": "重写后的正文"}


class FakeMemoryUpdater(MemoryUpdater):
    def __init__(self):
        pass

    async def build_memory(self, chapter_payload):
        return {"summary": chapter_payload["summary"], "character_updates": [], "foreshadowing": [], "timeline_events": []}


class FailingMemoryRepository(MemoryRepository):
    def create(self, commit: bool = True, refresh: bool = True, **kwargs):
        raise RuntimeError("memory write failed")


def test_chapter_export_helpers_format_readable_markdown(db_session) -> None:
    chapter = type(
        "ChapterLike",
        (),
        {
            "id": 1,
            "chapter_no": 2,
            "title": "第2章：风雨/夜",
            "quality_score": 88,
            "goal_score": 90,
            "consistency_pass": True,
            "chapter_plan_json": {"chapter_review": {"pass": True}},
            "summary": "摘要",
            "content": "正文",
        },
    )()

    assert _safe_filename(chapter.title)
    markdown = _chapter_to_markdown(chapter)
    assert "# 第2章：风雨/夜" in markdown
    assert "## 正文" in markdown
    assert "正文" in markdown


@pytest.mark.asyncio
async def test_novel_workflow(db_session) -> None:
    project = Project(
        title="测试书",
        genre="玄幻",
        target_audience="男频",
        style_prompt="热血",
        core_selling_points="升级流",
        status="active",
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    outline = Outline(project_id=project.id, outline_json={"worldview": {}, "protagonist": {}, "supporting_roles": []}, version=1)
    db_session.add(outline)
    db_session.commit()
    db_session.refresh(outline)

    chapter_repo = ChapterRepository(db_session)
    memory_repo = MemoryRepository(db_session)
    workflow = NovelWorkflow(
        chapter_planner=FakeChapterPlanner(),
        context_assembler=ContextAssembler(chapter_repo, memory_repo),
        chapter_writer=FakeWriter(),
        validator_service=FakeValidatorService(),
        chapter_rewriter=FakeRewriter(),
        memory_updater=FakeMemoryUpdater(),
        chapter_repo=chapter_repo,
        memory_repo=memory_repo,
        run_log_repo=RunLogRepository(db_session),
    )

    chapter = await workflow.generate_chapter(project, outline, 1)
    assert chapter.chapter_no == 1
    assert chapter.consistency_pass is True
    assert chapter.quality_score == 85
    assert chapter.goal_score == 90
    assert chapter.chapter_plan_json["chapter_review"]["pass"] is True
    assert chapter.chapter_plan_json["chapter_review"]["rewrite_happened"] is True
    assert chapter.chapter_plan_json["chapter_review"]["rewrite_attempts"] == 1
    assert chapter.chapter_plan_json["chapter_review"]["dimensions"]["quality_score"] == 85


class AlwaysFailingValidator(FakeValidatorService):
    async def validate(self, payload):
        self.calls += 1
        return {
            "passed": False,
            "consistency": {"pass": False, "issues": ["设定冲突"]},
            "quality": {"score": 70, "issues": ["节奏慢"]},
            "goal": {"score": 60, "issues": ["卖点弱"]},
        }


@pytest.mark.asyncio
async def test_novel_workflow_honors_max_rewrite_attempts(db_session, monkeypatch) -> None:
    project = Project(
        title="测试书",
        genre="玄幻",
        target_audience="男频",
        style_prompt="热血",
        core_selling_points="升级流",
        status="active",
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    outline = Outline(project_id=project.id, outline_json={"chapter_outlines": []}, version=1)
    db_session.add(outline)
    db_session.commit()
    db_session.refresh(outline)

    settings = type("S", (), {"max_rewrite_attempts": 2, "quality_threshold": 80, "goal_threshold": 85})()
    monkeypatch.setattr("app.services.orchestrator.novel_workflow.get_settings", lambda: settings)

    chapter_repo = ChapterRepository(db_session)
    memory_repo = MemoryRepository(db_session)
    validator = AlwaysFailingValidator()
    workflow = NovelWorkflow(
        chapter_planner=FakeChapterPlanner(),
        context_assembler=ContextAssembler(chapter_repo, memory_repo),
        chapter_writer=FakeWriter(),
        validator_service=validator,
        chapter_rewriter=FakeRewriter(),
        memory_updater=FakeMemoryUpdater(),
        chapter_repo=chapter_repo,
        memory_repo=memory_repo,
        run_log_repo=RunLogRepository(db_session),
    )

    chapter = await workflow.generate_chapter(project, outline, 1)
    assert validator.calls == 3
    assert chapter.chapter_plan_json["chapter_review"]["rewrite_attempts"] == 2


@pytest.mark.asyncio
async def test_novel_workflow_generates_multiple_chapters_sequentially(db_session) -> None:
    project = Project(
        title="测试书",
        genre="玄幻",
        target_audience="男频",
        style_prompt="热血",
        core_selling_points="升级流",
        status="active",
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    outline = Outline(project_id=project.id, outline_json={"chapter_outlines": []}, version=1)
    db_session.add(outline)
    db_session.commit()
    db_session.refresh(outline)

    chapter_repo = ChapterRepository(db_session)
    memory_repo = MemoryRepository(db_session)
    workflow = NovelWorkflow(
        chapter_planner=FakeChapterPlanner(),
        context_assembler=ContextAssembler(chapter_repo, memory_repo),
        chapter_writer=FakeWriter(),
        validator_service=FakeValidatorService(),
        chapter_rewriter=FakeRewriter(),
        memory_updater=FakeMemoryUpdater(),
        chapter_repo=chapter_repo,
        memory_repo=memory_repo,
        run_log_repo=RunLogRepository(db_session),
    )

    chapters = []
    for chapter_no in range(1, 4):
        chapters.append(await workflow.generate_chapter(project, outline, chapter_no))

    assert [chapter.chapter_no for chapter in chapters] == [1, 2, 3]
    assert len(chapter_repo.list_latest_versions_by_project(project.id, limit=10)) == 3


@pytest.mark.asyncio
async def test_novel_workflow_revises_existing_chapter_with_validation(db_session) -> None:
    project = Project(title="测试书", genre="玄幻", target_audience="男频", style_prompt="热血", core_selling_points="升级流", status="active")
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    outline = Outline(project_id=project.id, outline_json={"chapter_outlines": []}, version=1)
    db_session.add(outline)
    db_session.commit()
    db_session.refresh(outline)

    chapter_repo = ChapterRepository(db_session)
    memory_repo = MemoryRepository(db_session)
    original = chapter_repo.create(
        project_id=project.id,
        chapter_no=1,
        title="旧标题",
        chapter_plan_json={"chapter_no": 1, "title": "旧标题"},
        content="旧正文",
        summary="旧摘要",
        status="completed",
        quality_score=80,
        goal_score=85,
        consistency_pass=True,
    )
    workflow = NovelWorkflow(
        chapter_planner=FakeChapterPlanner(),
        context_assembler=ContextAssembler(chapter_repo, memory_repo),
        chapter_writer=FakeWriter(),
        validator_service=FakeValidatorService(),
        chapter_rewriter=FakeRewriter(),
        memory_updater=FakeMemoryUpdater(),
        chapter_repo=chapter_repo,
        memory_repo=memory_repo,
        run_log_repo=RunLogRepository(db_session),
    )

    revised = await workflow.revise_chapter(project, outline, original, "强化结尾")

    assert revised.id != original.id
    assert revised.chapter_no == original.chapter_no
    assert revised.content == "重写后的正文"
    assert revised.chapter_plan_json["chapter_review"]["pass"] is True
    assert revised.chapter_plan_json["revision_feedback"] == "强化结尾"


@pytest.mark.asyncio
async def test_novel_workflow_adopts_agent_content_with_formal_validation(db_session) -> None:
    project = Project(title="测试书", genre="玄幻", target_audience="男频", style_prompt="热血", core_selling_points="升级流", status="active")
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    outline = Outline(project_id=project.id, outline_json={"chapter_outlines": []}, version=1)
    db_session.add(outline)
    db_session.commit()
    db_session.refresh(outline)

    chapter_repo = ChapterRepository(db_session)
    memory_repo = MemoryRepository(db_session)
    workflow = NovelWorkflow(
        chapter_planner=FakeChapterPlanner(),
        context_assembler=ContextAssembler(chapter_repo, memory_repo),
        chapter_writer=FakeWriter(),
        validator_service=FakeValidatorService(),
        chapter_rewriter=FakeRewriter(),
        memory_updater=FakeMemoryUpdater(),
        chapter_repo=chapter_repo,
        memory_repo=memory_repo,
        run_log_repo=RunLogRepository(db_session),
    )

    adopted = await workflow.adopt_chapter_content(
        project=project,
        outline=outline,
        chapter_no=2,
        title="Agent 标题",
        content="Agent 正文",
        feedback="采纳但强化节奏",
        source={"type": "agent"},
    )

    assert adopted.chapter_no == 2
    assert adopted.chapter_plan_json["adopted_from_agent"] == {"type": "agent"}
    assert adopted.chapter_plan_json["chapter_review"]["pass"] is True
    assert adopted.content == "重写后的正文"


@pytest.mark.asyncio
async def test_novel_workflow_rolls_back_chapter_when_memory_write_fails(db_session) -> None:
    project = Project(title="测试书", genre="玄幻", target_audience="男频", style_prompt="热血", core_selling_points="升级流", status="active")
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    outline = Outline(project_id=project.id, outline_json={"chapter_outlines": []}, version=1)
    db_session.add(outline)
    db_session.commit()
    db_session.refresh(outline)

    chapter_repo = ChapterRepository(db_session)
    workflow = NovelWorkflow(
        chapter_planner=FakeChapterPlanner(),
        context_assembler=ContextAssembler(chapter_repo, MemoryRepository(db_session)),
        chapter_writer=FakeWriter(),
        validator_service=FakeValidatorService(),
        chapter_rewriter=FakeRewriter(),
        memory_updater=FakeMemoryUpdater(),
        chapter_repo=chapter_repo,
        memory_repo=FailingMemoryRepository(db_session),
        run_log_repo=RunLogRepository(db_session),
    )

    with pytest.raises(RuntimeError, match="memory write failed"):
        await workflow.generate_chapter(project, outline, 1)

    assert chapter_repo.list_by_project(project.id, limit=10) == []
    assert MemoryRepository(db_session).list_by_project(project.id) == []

    run_logs = list(db_session.execute(select(RunLog).where(RunLog.project_id == project.id)).scalars().all())
    assert len(run_logs) == 1
    assert run_logs[0].status == "failed"
    assert run_logs[0].chapter_id is None


def test_chapter_repo_lists_latest_versions_without_200_row_truncation(db_session) -> None:
    project = Project(title="测试书", genre="玄幻", target_audience="男频", style_prompt="热血", core_selling_points="升级流", status="active")
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)

    chapter_repo = ChapterRepository(db_session)
    for chapter_no in range(1, 211):
        chapter_repo.create(
            project_id=project.id,
            chapter_no=chapter_no,
            title=f"第{chapter_no}章",
            chapter_plan_json={"chapter_no": chapter_no},
            content="正文",
            summary="摘要",
            status="completed",
            quality_score=80,
            goal_score=85,
            consistency_pass=True,
        )
    chapter_repo.create(
        project_id=project.id,
        chapter_no=1,
        title="第1章修订版",
        chapter_plan_json={"chapter_no": 1, "revision": 2},
        content="正文2",
        summary="摘要2",
        status="completed",
        quality_score=88,
        goal_score=90,
        consistency_pass=True,
    )

    latest = chapter_repo.list_latest_versions_by_project(project.id, limit=500)

    assert len(latest) == 210
    chapter_one = next(chapter for chapter in latest if chapter.chapter_no == 1)
    assert chapter_one.title == "第1章修订版"
