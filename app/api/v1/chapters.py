import io
import zipfile

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.repositories.chapter_repo import ChapterRepository
from app.repositories.knowledge_novel_repo import KnowledgeNovelRepository
from app.repositories.memory_repo import MemoryRepository
from app.repositories.outline_repo import OutlineRepository
from app.repositories.project_repo import ProjectRepository
from app.repositories.run_log_repo import RunLogRepository
from app.schemas.chapter import ChapterAdoptAgentRequest, ChapterApproveRequest, ChapterDraftRequest, ChapterDraftReviseRequest, ChapterGenerateRequest, ChapterRangeGenerateRequest, ChapterRead, ChapterReviseRequest
from app.services.llm.deepseek_client import DeepSeekClient
from app.services.llm.prompt_loader import PromptLoader
from app.services.memory.context_assembler import ContextAssembler
from app.services.memory.memory_updater import MemoryUpdater
from app.services.orchestrator.novel_workflow import NovelWorkflow
from app.services.planner.chapter_planner import ChapterPlanner
from app.services.rewriter.chapter_rewriter import ChapterRewriter
from app.services.validator.consistency_validator import ConsistencyValidator
from app.services.validator.goal_validator import GoalValidator
from app.services.validator.quality_validator import QualityValidator
from app.services.validator.validator_service import ValidatorService
from app.services.writer.chapter_writer import ChapterWriter
from app.services.project_fs.file_manager import ProjectFileManager

router = APIRouter(prefix="/chapters", tags=["chapters"])


def build_workflow(db: Session, llm_client: DeepSeekClient | None = None) -> NovelWorkflow:
    llm_client = llm_client or DeepSeekClient()
    prompt_loader = PromptLoader()
    chapter_repo = ChapterRepository(db)
    memory_repo = MemoryRepository(db)
    knowledge_repo = KnowledgeNovelRepository(db)
    return NovelWorkflow(
        chapter_planner=ChapterPlanner(llm_client, prompt_loader),
        context_assembler=ContextAssembler(chapter_repo, memory_repo, knowledge_repo),
        chapter_writer=ChapterWriter(llm_client, prompt_loader),
        validator_service=ValidatorService(
            ConsistencyValidator(llm_client, prompt_loader),
            QualityValidator(llm_client, prompt_loader),
            GoalValidator(llm_client, prompt_loader),
        ),
        chapter_rewriter=ChapterRewriter(llm_client, prompt_loader),
        memory_updater=MemoryUpdater(llm_client),
        chapter_repo=chapter_repo,
        memory_repo=memory_repo,
        run_log_repo=RunLogRepository(db),
    )


@router.post("/generate", response_model=ChapterRead)
async def generate_chapter(payload: ChapterGenerateRequest, db: Session = Depends(get_db_session)):
    project = ProjectRepository(db).get(payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(payload.project_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    try:
        llm_client = DeepSeekClient()
        llm_client.ensure_ready(db, allow_mock=False)
        workflow = build_workflow(db, DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db)))
        return await workflow.generate_chapter(project, outline, payload.chapter_no)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/generate-draft", response_model=ChapterRead)
async def generate_draft(payload: ChapterDraftRequest, db: Session = Depends(get_db_session)):
    project = ProjectRepository(db).get(payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(payload.project_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    try:
        llm_client = DeepSeekClient()
        llm_client.ensure_ready(db, allow_mock=False)
        workflow = build_workflow(db, DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db)))
        return await workflow.generate_draft(project, outline, payload.chapter_no)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/approve", response_model=ChapterRead)
async def approve_chapter(payload: ChapterApproveRequest, db: Session = Depends(get_db_session)):
    try:
        workflow = build_workflow(db)
        return await workflow.approve_chapter(payload.chapter_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/revise-draft", response_model=ChapterRead)
async def revise_draft(payload: ChapterDraftReviseRequest, db: Session = Depends(get_db_session)):
    chapter = ChapterRepository(db).get(payload.chapter_id)
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    project = ProjectRepository(db).get(chapter.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(project.id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    try:
        llm_client = DeepSeekClient()
        llm_client.ensure_ready(db, allow_mock=False)
        workflow = build_workflow(db, DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db)))
        return await workflow.revise_draft(project, outline, chapter, payload.feedback)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/generate-range", response_model=list[ChapterRead])
async def generate_chapter_range(payload: ChapterRangeGenerateRequest, db: Session = Depends(get_db_session)):
    if payload.start_chapter_no < 1 or payload.end_chapter_no < payload.start_chapter_no:
        raise HTTPException(status_code=400, detail="章节范围不合法。")
    if payload.end_chapter_no - payload.start_chapter_no + 1 > 20:
        raise HTTPException(status_code=400, detail="一次最多生成 20 章。")
    project = ProjectRepository(db).get(payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(payload.project_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    try:
        llm_client = DeepSeekClient()
        llm_client.ensure_ready(db, allow_mock=False)
        workflow = build_workflow(db, DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db)))
        chapters = []
        for chapter_no in range(payload.start_chapter_no, payload.end_chapter_no + 1):
            chapters.append(await workflow.generate_chapter(project, outline, chapter_no))
        return chapters
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/revise", response_model=ChapterRead)
async def revise_chapter(payload: ChapterReviseRequest, db: Session = Depends(get_db_session)):
    chapter = ChapterRepository(db).get(payload.chapter_id)
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    project = ProjectRepository(db).get(chapter.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(project.id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    try:
        llm_client = DeepSeekClient()
        llm_client.ensure_ready(db, allow_mock=False)
        workflow = build_workflow(db, DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db)))
        return await workflow.revise_chapter(project, outline, chapter, payload.feedback)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/adopt-agent", response_model=ChapterRead)
async def adopt_agent_chapter(payload: ChapterAdoptAgentRequest, db: Session = Depends(get_db_session)):
    project = ProjectRepository(db).get(payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(payload.project_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")

    file_manager = ProjectFileManager()
    final_path = file_manager.resolve_project_file(
        payload.project_name,
        f"chapters/chapter_{payload.chapter_no:03d}_final.md",
    )
    if not final_path.exists() or not final_path.is_file():
        raise HTTPException(status_code=404, detail="Agent final chapter not found")
    content = file_manager.read_text(final_path)
    title = _extract_markdown_title(content) or f"第{payload.chapter_no}章"
    try:
        llm_client = DeepSeekClient()
        llm_client.ensure_ready(db, allow_mock=False)
        workflow = build_workflow(db, DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db)))
        return await workflow.adopt_chapter_content(
            project=project,
            outline=outline,
            chapter_no=payload.chapter_no,
            title=title,
            content=content,
            feedback=payload.feedback,
            source={"type": "agent", "project_name": payload.project_name, "file": str(final_path.relative_to(file_manager.project_dir(payload.project_name)))},
        )
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _extract_markdown_title(content: str) -> str | None:
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip() or None
    return None


@router.get("/export")
def export_project_chapters(
    project_id: int = Query(..., ge=1),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db_session),
):
    project = ProjectRepository(db).get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    chapters = ChapterRepository(db).list_latest_versions_by_project(project_id=project_id, limit=limit)
    if not chapters:
        raise HTTPException(status_code=404, detail="No chapters to export")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        manifest_lines = [f"# {project.title} 正式章节导出", ""]
        for chapter in sorted(chapters, key=lambda item: item.chapter_no):
            filename = f"chapter_{chapter.chapter_no:03d}_{_safe_filename(chapter.title)}.md"
            content = _chapter_to_markdown(chapter)
            archive.writestr(filename, content)
            manifest_lines.append(f"- 第 {chapter.chapter_no} 章：{chapter.title} · ID {chapter.id}")
        archive.writestr("manifest.md", "\n".join(manifest_lines) + "\n")
    buffer.seek(0)
    filename = f"project-{project_id}-chapters-export.zip"
    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _safe_filename(value: str) -> str:
    cleaned = "".join(char if char.isalnum() or char in "-_" else "-" for char in value.strip())
    cleaned = "-".join(part for part in cleaned.split("-") if part)
    return (cleaned or "untitled")[:60]


def _chapter_to_markdown(chapter) -> str:
    review = (chapter.chapter_plan_json or {}).get("chapter_review") or {}
    lines = [
        f"# {chapter.title}",
        "",
        f"- 章节 ID：{chapter.id}",
        f"- 章节号：{chapter.chapter_no}",
        f"- 质量分：{chapter.quality_score}",
        f"- 目标对齐：{chapter.goal_score}",
        f"- 一致性：{'通过' if chapter.consistency_pass else '未通过'}",
        f"- 审查：{'通过' if review.get('pass') else '需优化'}",
        "",
        "## 摘要",
        "",
        chapter.summary or "暂无摘要",
        "",
        "## 正文",
        "",
        chapter.content or "",
        "",
    ]
    return "\n".join(lines)


@router.get("/{chapter_id}", response_model=ChapterRead)
def get_chapter(chapter_id: int, db: Session = Depends(get_db_session)):
    chapter = ChapterRepository(db).get(chapter_id)
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    return chapter


@router.get("", response_model=list[ChapterRead])
def list_chapters(
    project_id: int = Query(..., ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db_session),
):
    project = ProjectRepository(db).get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ChapterRepository(db).list_latest_versions_by_project(project_id=project_id, limit=limit)
