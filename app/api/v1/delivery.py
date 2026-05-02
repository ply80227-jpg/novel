from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.repositories.chapter_repo import ChapterRepository
from app.repositories.outline_repo import OutlineRepository
from app.repositories.project_repo import ProjectRepository
from app.services.agent.production_service import AgentProductionService
from app.services.project_fs.file_manager import ProjectFileManager

router = APIRouter(prefix="/delivery", tags=["delivery"])


@router.get("/status")
def get_delivery_status(
    project_id: int | None = Query(default=None, ge=1),
    agent_project_name: str | None = Query(default=None),
    db: Session = Depends(get_db_session),
):
    project = ProjectRepository(db).get(project_id) if project_id else None
    if project_id and not project:
        raise HTTPException(status_code=404, detail="Project not found")

    outline = OutlineRepository(db).get_latest_by_project(project_id) if project_id else None
    chapters = ChapterRepository(db).list_latest_versions_by_project(project_id, limit=500) if project_id else []
    agent_status = _agent_status(agent_project_name.strip()) if agent_project_name and agent_project_name.strip() else _empty_agent_status()
    model_stage = {"key": "settings", "status": "unknown", "title": "模型状态由前端配置判断", "deliverables": []}
    project_stage = {
        "key": "project",
        "status": "done" if project and outline else "active" if project else "pending",
        "title": "项目与总纲就绪" if project and outline else "项目已创建，等待总纲" if project else "等待创建正式项目",
        "deliverables": [
            item
            for item in [
                {"label": "正式项目", "ready": bool(project), "id": project.id if project else None, "title": project.title if project else None},
                {"label": "最新总纲", "ready": bool(outline), "id": outline.id if outline else None, "version": outline.version if outline else None},
            ]
        ],
    }
    agent_stage = {
        "key": "agent",
        "status": "done" if agent_status["final_chapters"] else "active" if project and outline else "pending",
        "title": "Agent 试写已产出" if agent_status["final_chapters"] else "等待 Agent 试写",
        "deliverables": [agent_status],
    }
    formal_stage = {
        "key": "formal",
        "status": "done" if chapters else "active" if agent_status["final_chapters"] else "pending",
        "title": "正式章节已交付" if chapters else "等待正式章节交付",
        "deliverables": [
            {
                "label": "正式章节",
                "ready": bool(chapters),
                "count": len(chapters),
                "latest_chapter_no": max((chapter.chapter_no for chapter in chapters), default=None),
            }
        ],
    }
    return {
        "project_id": project_id,
        "agent_project_name": agent_project_name,
        "current_stage": _current_stage([project_stage, agent_stage, formal_stage]),
        "stages": [model_stage, project_stage, agent_stage, formal_stage],
    }


def _agent_status(project_name: str) -> dict:
    file_manager = ProjectFileManager()
    project_dir = file_manager.project_dir(project_name)
    if not project_dir.exists():
        return _empty_agent_status(project_name)
    final_chapters = sorted((project_dir / "chapters").glob("chapter_*_final.md")) if (project_dir / "chapters").exists() else []
    review_logs = sorted((project_dir / "review_logs").glob("*.json")) if (project_dir / "review_logs").exists() else []
    runs = AgentProductionService(type("DirectorLike", (), {"file_manager": file_manager})()).list_runs(project_name)
    latest_chapter_no = None
    if final_chapters:
        latest_chapter_no = max(_extract_chapter_no(path.name) for path in final_chapters)
    return {
        "label": "Agent 试写",
        "ready": bool(final_chapters),
        "project_name": project_name,
        "final_chapters": len(final_chapters),
        "review_logs": len(review_logs),
        "runs": len(runs),
        "latest_chapter_no": latest_chapter_no,
    }


def _empty_agent_status(project_name: str | None = None) -> dict:
    return {
        "label": "Agent 试写",
        "ready": False,
        "project_name": project_name,
        "final_chapters": 0,
        "review_logs": 0,
        "runs": 0,
        "latest_chapter_no": None,
    }


def _extract_chapter_no(filename: str) -> int:
    try:
        return int(filename.split("_")[1])
    except (IndexError, ValueError):
        return 0


def _current_stage(stages: list[dict]) -> str:
    for stage in stages:
        if stage["status"] == "active":
            return stage["key"]
    done = [stage for stage in stages if stage["status"] == "done"]
    return done[-1]["key"] if done else "settings"
