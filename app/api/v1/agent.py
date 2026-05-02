import asyncio
import io
import json
import zipfile
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.agents.director_agent import DirectorAgent
from app.agents.planner_agent import PlannerAgent
from app.agents.reviewer_agent import ReviewerAgent
from app.agents.writer_agent import WriterAgent
from app.db.session import get_db_session
from app.schemas.agent import (
    AgentChapterDetailResponse,
    AgentChapterGenerateRequest,
    AgentChapterOptimizeRangeRequest,
    AgentChapterOptimizeRequest,
    AgentChapterRangeGenerateRequest,
    AgentChapterReviseRequest,
    AgentFileReadResponse,
    AgentPipelineRunRequest,
    AgentProjectInitRequest,
    AgentResumeRunRequest,
)
from app.services.llm.deepseek_client import DeepSeekClient
from app.services.llm.prompt_loader import PromptLoader
from app.services.agent.production_service import AgentProductionService
from app.services.project_fs.file_manager import ProjectFileManager

router = APIRouter(prefix="/agent", tags=["agent"])


def _optimize_run_id(prefix: str = "optimize") -> str:
    return f"{prefix}_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S_%f')}"


def _save_optimize_run(director: DirectorAgent, project_name: str, run: dict) -> dict:
    project_dir = director.file_manager.ensure_project_structure(project_name)
    run.setdefault("heartbeat_at", datetime.now(UTC).isoformat())
    run["updated_at"] = datetime.now(UTC).isoformat()
    director.file_manager.write_text(project_dir / "runs" / f"{run['run_id']}.json", json.dumps(run, ensure_ascii=False, indent=2))
    return run


def _new_optimize_run(project_name: str, run_id: str, command: str, payload: dict) -> dict:
    now = datetime.now(UTC).isoformat()
    return {
        "run_id": run_id,
        "command": command,
        "project_name": project_name,
        "status": "running",
        "saved_at": now,
        "heartbeat_at": now,
        "updated_at": now,
        "payload": payload,
        "result": None,
        "error": None,
    }


def _complete_optimize_run(director: DirectorAgent, project_name: str, run: dict, result: dict) -> dict:
    run["status"] = "completed"
    run["heartbeat_at"] = datetime.now(UTC).isoformat()
    run["updated_at"] = datetime.now(UTC).isoformat()
    run["result"] = result
    run["error"] = None
    return _save_optimize_run(director, project_name, run)


def _fail_optimize_run(director: DirectorAgent, project_name: str, run: dict, exc: Exception) -> dict:
    run["status"] = "failed"
    run["heartbeat_at"] = datetime.now(UTC).isoformat()
    run["updated_at"] = datetime.now(UTC).isoformat()
    run["error"] = {"type": exc.__class__.__name__, "message": str(exc)}
    return _save_optimize_run(director, project_name, run)


async def _heartbeat_optimize_run(service: AgentProductionService, project_name: str, run_id: str) -> None:
    while True:
        await asyncio.sleep(service.HEARTBEAT_INTERVAL_SECONDS)
        try:
            run = service.touch_run(project_name, run_id)
        except FileNotFoundError:
            return
        if run.get("status") != "running":
            return


def build_director(
    planner_client: DeepSeekClient | None = None,
    writer_client: DeepSeekClient | None = None,
    reviewer_client: DeepSeekClient | None = None,
) -> DirectorAgent:
    planner_client = planner_client or DeepSeekClient()
    writer_client = writer_client or planner_client
    reviewer_client = reviewer_client or writer_client
    prompt_loader = PromptLoader()
    file_manager = ProjectFileManager()
    return DirectorAgent(
        file_manager=file_manager,
        planner_agent=PlannerAgent(planner_client, prompt_loader),
        writer_agent=WriterAgent(writer_client, prompt_loader),
        reviewer_agent=ReviewerAgent(reviewer_client, prompt_loader),
    )


def build_role_director(db: Session) -> DirectorAgent:
    llm_client = DeepSeekClient()
    return build_director(
        planner_client=DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db, role="outline")),
        writer_client=DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db, role="writer")),
        reviewer_client=DeepSeekClient(runtime_config=llm_client.resolve_runtime_config(db, role="reviewer")),
    )


@router.post("/projects/init")
async def init_agent_project(payload: AgentProjectInitRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="outline", allow_mock=False)
        director = build_role_director(db)
        return await director.init_project(**payload.model_dump())
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/chapters/generate")
async def generate_agent_chapter(payload: AgentChapterGenerateRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        director = build_role_director(db)
        return await director.generate_chapter(payload.project_name, payload.chapter_no)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/chapters/generate-range")
async def generate_agent_chapter_range(payload: AgentChapterRangeGenerateRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        if payload.auto_init:
            llm_client.ensure_ready(db, role="outline", allow_mock=False)
        director = build_role_director(db)
        service = AgentProductionService(director)
        run = service.start_chapter_range(
            project_name=payload.project_name,
            start_chapter_no=payload.start_chapter_no,
            end_chapter_no=payload.end_chapter_no,
            skip_existing=payload.skip_existing,
            continue_on_error=payload.continue_on_error,
        )

        async def run_in_background() -> None:
            try:
                if payload.auto_init and payload.idea:
                    project_dir = director.file_manager.project_dir(payload.project_name)
                    missing_project_files = [
                        filename
                        for filename in AgentProductionService.REQUIRED_PROJECT_FILES
                        if not (project_dir / filename).exists()
                    ]
                    if missing_project_files:
                        await director.init_project(
                            project_name=payload.project_name,
                            idea=payload.idea,
                            genre=payload.genre,
                            target_audience=payload.target_audience,
                            style_hint=payload.style_hint,
                        )
                await service.execute_run(payload.project_name, run["run_id"])
            except Exception as exc:
                service.fail_run(payload.project_name, run["run_id"], exc)

        asyncio.create_task(run_in_background())
        return run
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/chapters/revise")
async def revise_agent_chapter(payload: AgentChapterReviseRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        if payload.run_review:
            llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        director = build_role_director(db)
        return await director.revise_chapter_with_feedback(**payload.model_dump())
    except (RuntimeError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/chapters/optimize")
async def optimize_agent_chapter(payload: AgentChapterOptimizeRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        director = build_role_director(db)
        run_id = _optimize_run_id("optimize")
        run = _new_optimize_run(payload.project_name, run_id, "optimize-chapter", payload.model_dump())
        _save_optimize_run(director, payload.project_name, run)
        service = AgentProductionService(director)

        async def run_in_background() -> None:
            from app import cli as cli_module

            heartbeat_task = asyncio.get_running_loop().create_task(_heartbeat_optimize_run(service, payload.project_name, run["run_id"]))
            try:
                result = await cli_module.optimize_chapter(
                    director,
                    payload.project_name,
                    payload.chapter_no,
                    rounds=payload.rounds,
                    feedback=payload.feedback,
                    base_file=payload.base_file,
                    review_file=payload.review_file,
                    generate_if_missing=not payload.skip_generate_if_missing,
                    retries=payload.retries,
                )
                _complete_optimize_run(director, payload.project_name, run, result)
            except Exception as exc:
                _fail_optimize_run(director, payload.project_name, run, exc)
            finally:
                heartbeat_task.cancel()
                try:
                    await heartbeat_task
                except asyncio.CancelledError:
                    pass

        asyncio.create_task(run_in_background())
        return run
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/chapters/optimize-range")
async def optimize_agent_chapter_range(payload: AgentChapterOptimizeRangeRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        director = build_role_director(db)
        run_id = _optimize_run_id("optimize_range")
        run = _new_optimize_run(payload.project_name, run_id, "optimize-range", payload.model_dump())
        _save_optimize_run(director, payload.project_name, run)
        service = AgentProductionService(director)

        async def run_in_background() -> None:
            from app import cli as cli_module

            heartbeat_task = asyncio.get_running_loop().create_task(_heartbeat_optimize_run(service, payload.project_name, run["run_id"]))
            try:
                result = await cli_module.optimize_range(
                    director,
                    payload.project_name,
                    payload.start_chapter_no,
                    payload.end_chapter_no,
                    rounds=payload.rounds,
                    feedback=payload.feedback,
                    generate_if_missing=not payload.skip_generate_if_missing,
                    continue_on_error=payload.continue_on_error,
                    concurrency=payload.concurrency,
                    retries=payload.retries,
                )
                _complete_optimize_run(director, payload.project_name, run, result)
            except Exception as exc:
                _fail_optimize_run(director, payload.project_name, run, exc)
            finally:
                heartbeat_task.cancel()
                try:
                    await heartbeat_task
                except asyncio.CancelledError:
                    pass

        asyncio.create_task(run_in_background())
        return run
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/pipeline/run")
async def run_agent_pipeline(payload: AgentPipelineRunRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="outline", allow_mock=False)
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        director = build_role_director(db)
        run_id = _optimize_run_id("pipeline")
        run = _new_optimize_run(payload.project_name, run_id, "pipeline-run", payload.model_dump())
        _save_optimize_run(director, payload.project_name, run)
        service = AgentProductionService(director)

        async def run_in_background() -> None:
            from app import cli as cli_module

            heartbeat_task = asyncio.get_running_loop().create_task(_heartbeat_optimize_run(service, payload.project_name, run["run_id"]))
            try:
                project_dir = director.file_manager.ensure_project_structure(payload.project_name)
                missing_project_files = [
                    filename
                    for filename in AgentProductionService.REQUIRED_PROJECT_FILES
                    if not (project_dir / filename).exists()
                ]
                init_result = None
                if missing_project_files:
                    init_result = await director.init_project(
                        project_name=payload.project_name,
                        idea=payload.idea,
                        genre=payload.genre,
                        target_audience=payload.target_audience,
                        style_hint=payload.style_hint,
                    )
                project_docs_result = None
                if payload.optimize_project_docs:
                    project_docs_result = await director.optimize_project_docs(
                        payload.project_name,
                        rounds=payload.project_doc_rounds,
                    )

                optimize_result = await cli_module.optimize_range(
                    director,
                    payload.project_name,
                    payload.start_chapter_no,
                    payload.end_chapter_no,
                    rounds=payload.rounds,
                    feedback=payload.feedback,
                    generate_if_missing=True,
                    continue_on_error=payload.continue_on_error,
                    concurrency=payload.concurrency,
                    retries=payload.retries,
                )
                result = {
                    "project_name": payload.project_name,
                    "start_chapter_no": payload.start_chapter_no,
                    "end_chapter_no": payload.end_chapter_no,
                    "initialized": bool(init_result),
                    "init_result": init_result,
                    "project_docs_optimized": bool(project_docs_result),
                    "project_docs_result": project_docs_result,
                    "status": optimize_result.get("status"),
                    "summary": optimize_result.get("summary", {}),
                    "chapters": optimize_result.get("chapters", []),
                    "errors": optimize_result.get("errors", []),
                    "optimization": optimize_result,
                }
                _complete_optimize_run(director, payload.project_name, run, result)
            except Exception as exc:
                _fail_optimize_run(director, payload.project_name, run, exc)
            finally:
                heartbeat_task.cancel()
                try:
                    await heartbeat_task
                except asyncio.CancelledError:
                    pass

        asyncio.create_task(run_in_background())
        return run
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/runs/resume")
async def resume_agent_run(payload: AgentResumeRunRequest, db: Session = Depends(get_db_session)):
    llm_client = DeepSeekClient()
    try:
        llm_client.ensure_ready(db, role="writer", allow_mock=False)
        llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
        director = build_role_director(db)
        run_id = _optimize_run_id("resume")
        run = _new_optimize_run(payload.project_name, run_id, "resume-run", payload.model_dump())
        _save_optimize_run(director, payload.project_name, run)
        service = AgentProductionService(director)

        async def run_in_background() -> None:
            from app import cli as cli_module

            heartbeat_task = asyncio.get_running_loop().create_task(_heartbeat_optimize_run(service, payload.project_name, run["run_id"]))
            try:
                result = await cli_module.resume_optimization_run(
                    director,
                    payload.project_name,
                    payload.run_id,
                    rounds=payload.rounds,
                    feedback=payload.feedback,
                    continue_on_error=payload.continue_on_error,
                    concurrency=payload.concurrency,
                    retries=payload.retries,
                )
                _complete_optimize_run(director, payload.project_name, run, result)
            except Exception as exc:
                _fail_optimize_run(director, payload.project_name, run, exc)
            finally:
                heartbeat_task.cancel()
                try:
                    await heartbeat_task
                except asyncio.CancelledError:
                    pass

        asyncio.create_task(run_in_background())
        return run
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/projects/{project_name}/files")
def list_agent_project_files(project_name: str):
    return {"files": build_director().list_project_files(project_name)}


@router.get("/projects/{project_name}/file", response_model=AgentFileReadResponse)
def read_agent_project_file(project_name: str, path: str = Query(...)):
    director = build_director()
    try:
        return director.read_project_file(project_name, path)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/projects/{project_name}/chapters/{chapter_no}", response_model=AgentChapterDetailResponse)
def get_agent_chapter_details(project_name: str, chapter_no: int):
    return build_director().get_chapter_details(project_name, chapter_no)


@router.get("/projects/{project_name}/runs")
def list_agent_project_runs(project_name: str):
    return {"runs": AgentProductionService(build_director()).list_runs(project_name)}


@router.get("/projects/{project_name}/runs/{run_id}")
def get_agent_project_run(project_name: str, run_id: str):
    try:
        return AgentProductionService(build_director()).get_run(project_name, run_id)
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/projects/{project_name}/export")
def export_agent_project(project_name: str):
    director = build_director()
    file_manager = director.file_manager
    project_dir = file_manager.project_dir(project_name)
    if not project_dir.exists() or not project_dir.is_dir():
        raise HTTPException(status_code=404, detail="Agent project not found")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(project_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(project_dir).as_posix())
    buffer.seek(0)
    filename = f"{file_manager.project_slug(project_name)}-agent-export.zip"
    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/projects/{project_name}/reset")
def reset_agent_project(project_name: str):
    return build_director().reset_project(project_name)
