import asyncio

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, get_db_session
from app.repositories.outline_repo import OutlineRepository
from app.repositories.project_repo import ProjectRepository
from app.schemas.outline import OutlineGenerateRequest, OutlineRead, OutlineReviseRequest
from app.services.llm.deepseek_client import DeepSeekClient
from app.services.llm.prompt_loader import PromptLoader
from app.services.planner.outline_run_service import OutlineRunService
from app.services.planner.outline_service import OutlineService

router = APIRouter(prefix="/outlines", tags=["outlines"])


def build_outline_service(db: Session) -> tuple[ProjectRepository, OutlineRepository, OutlineService]:
    project_repo = ProjectRepository(db)
    outline_repo = OutlineRepository(db)
    llm_client = DeepSeekClient()
    llm_client.ensure_ready(db, role="outline", allow_mock=False)
    service = OutlineService(
        DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db, role="outline")),
        PromptLoader(),
        outline_repo,
    )
    return project_repo, outline_repo, service


@router.post("/generate", response_model=OutlineRead)
async def generate_outline(payload: OutlineGenerateRequest, db: Session = Depends(get_db_session)):
    try:
        project_repo, _, service = build_outline_service(db)
        project = project_repo.get(payload.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        return await service.generate(project)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/latest/{project_id}", response_model=OutlineRead)
def get_latest_outline(project_id: int, db: Session = Depends(get_db_session)):
    project = ProjectRepository(db).get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    outline = OutlineRepository(db).get_latest_by_project(project_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    return outline


@router.post("/revise", response_model=OutlineRead)
async def revise_outline(payload: OutlineReviseRequest, db: Session = Depends(get_db_session)):
    try:
        project_repo, outline_repo, service = build_outline_service(db)
        project = project_repo.get(payload.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        outline = outline_repo.get(payload.outline_id) if payload.outline_id else outline_repo.get_latest_by_project(payload.project_id)
        if not outline or outline.project_id != payload.project_id:
            raise HTTPException(status_code=404, detail="Outline not found")
        return await service.revise(project, outline.outline_json, payload.feedback, payload.preserve_existing_chapters)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/generate-run")
async def generate_outline_run(payload: OutlineGenerateRequest, db: Session = Depends(get_db_session)):
    try:
        project_repo, _, _ = build_outline_service(db)
        project = project_repo.get(payload.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        run_service = OutlineRunService()
        run = run_service.create_run(project.title, "generate-outline", payload.model_dump())

        async def run_in_background() -> None:
            bg_db = SessionLocal()
            try:
                bg_project_repo, _, bg_service = build_outline_service(bg_db)
                bg_project = bg_project_repo.get(payload.project_id)
                if not bg_project:
                    raise RuntimeError("Project not found")
                outline = await bg_service.generate(bg_project)
                run_service.complete_run(project.title, run, {"outline": {"id": outline.id, "project_id": outline.project_id, "outline_json": outline.outline_json, "version": outline.version}})
            except Exception as exc:
                run_service.fail_run(project.title, run, exc)
            finally:
                bg_db.close()

        asyncio.create_task(run_in_background())
        return run
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/revise-run")
async def revise_outline_run(payload: OutlineReviseRequest, db: Session = Depends(get_db_session)):
    try:
        project_repo, outline_repo, _ = build_outline_service(db)
        project = project_repo.get(payload.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        outline = outline_repo.get(payload.outline_id) if payload.outline_id else outline_repo.get_latest_by_project(payload.project_id)
        if not outline or outline.project_id != payload.project_id:
            raise HTTPException(status_code=404, detail="Outline not found")
        run_service = OutlineRunService()
        run = run_service.create_run(project.title, "revise-outline", payload.model_dump())

        async def run_in_background() -> None:
            bg_db = SessionLocal()
            try:
                bg_project_repo, bg_outline_repo, bg_service = build_outline_service(bg_db)
                bg_project = bg_project_repo.get(payload.project_id)
                if not bg_project:
                    raise RuntimeError("Project not found")
                bg_outline = bg_outline_repo.get(payload.outline_id) if payload.outline_id else bg_outline_repo.get_latest_by_project(payload.project_id)
                if not bg_outline or bg_outline.project_id != payload.project_id:
                    raise RuntimeError("Outline not found")
                revised = await bg_service.revise(bg_project, bg_outline.outline_json, payload.feedback, payload.preserve_existing_chapters)
                run_service.complete_run(project.title, run, {"outline": {"id": revised.id, "project_id": revised.project_id, "outline_json": revised.outline_json, "version": revised.version}})
            except Exception as exc:
                run_service.fail_run(project.title, run, exc)
            finally:
                bg_db.close()

        asyncio.create_task(run_in_background())
        return run
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/runs/{project_title}")
def list_outline_runs(project_title: str):
    return {"runs": OutlineRunService().list_runs(project_title)}


@router.get("/runs/{project_title}/{run_id}")
def get_outline_run(project_title: str, run_id: str):
    try:
        return OutlineRunService().get_run(project_title, run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/review/{outline_id}", response_model=OutlineRead)
async def review_outline(outline_id: int, db: Session = Depends(get_db_session)):
    outline_repo = OutlineRepository(db)
    outline = outline_repo.get(outline_id)
    if not outline:
        raise HTTPException(status_code=404, detail="Outline not found")
    project = ProjectRepository(db).get(outline.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="outline", allow_mock=False)
        llm_client = DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db, role="outline"))
        service = OutlineService(llm_client, PromptLoader(), outline_repo)
        reviewed = await service.review_existing(project, outline.id, outline.outline_json)
        if not reviewed:
            raise HTTPException(status_code=404, detail="Outline not found")
        return reviewed
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
