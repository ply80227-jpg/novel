import json
from datetime import UTC, datetime, timedelta

import pytest

from app.services.agent.production_service import AgentProductionService
from app.services.project_fs.file_manager import ProjectFileManager


class ProductionFakeDirector:
    def __init__(self, file_manager, fail_on: int | None = None):
        self.file_manager = file_manager
        self.fail_on = fail_on
        self.generated = []

    async def generate_chapter(self, project_name: str, chapter_no: int) -> dict:
        if self.fail_on == chapter_no:
            raise RuntimeError("writer timeout")
        self.generated.append(chapter_no)
        project_dir = self.file_manager.ensure_project_structure(project_name)
        final_file = project_dir / "chapters" / f"chapter_{chapter_no:03d}_final.md"
        self.file_manager.write_text(final_file, f"chapter {chapter_no}")
        return {
            "project_dir": str(project_dir),
            "chapter_no": chapter_no,
            "final_file": str(final_file.relative_to(project_dir)),
            "review_files": [],
            "review_pass": True,
            "rewrite_attempts": 0,
        }


def init_project_files(file_manager: ProjectFileManager, project_name: str):
    project_dir = file_manager.ensure_project_structure(project_name)
    for filename in AgentProductionService.REQUIRED_PROJECT_FILES:
        file_manager.write_text(project_dir / filename, filename)
    return project_dir


def test_agent_production_list_runs_returns_lightweight_summaries(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    project_dir = init_project_files(file_manager, "demo")
    full_run = {
        "run_id": "pipeline_1",
        "command": "pipeline-run",
        "project_name": "demo",
        "status": "completed",
        "payload": {"start_chapter_no": 1, "end_chapter_no": 1},
        "result": {
            "initialized": False,
            "optimization": {
                "start_chapter_no": 1,
                "end_chapter_no": 1,
                "summary": {"total": 1, "succeeded": 1, "failed": 0, "ready": 1},
                "chapters": [
                    {
                        "chapter_no": 1,
                        "final_ready": True,
                        "final_score": 88,
                        "chapter_details": {"final_content": "x" * 5000},
                    }
                ],
                "errors": [],
            },
        },
    }
    file_manager.write_text(project_dir / "runs" / "pipeline_1.json", json.dumps(full_run))

    runs = AgentProductionService(ProductionFakeDirector(file_manager)).list_runs("demo")

    assert runs == [
        {
            "run_id": "pipeline_1",
            "command": "pipeline-run",
            "project_name": "demo",
            "status": "completed",
            "saved_at": None,
            "created_at": None,
            "heartbeat_at": None,
            "last_heartbeat_at": None,
            "updated_at": None,
            "finished_at": None,
            "payload": {"start_chapter_no": 1, "end_chapter_no": 1},
            "start_chapter_no": 1,
            "end_chapter_no": 1,
            "chapter_no": None,
            "current_chapter_no": None,
            "summary": {"total": 1, "succeeded": 1, "failed": 0, "ready": 1},
            "initialized": False,
            "latest_chapter_no": 1,
            "latest_final_ready": True,
            "latest_final_score": 88,
            "error": None,
            "error_count": 0,
            "is_stale": False,
        }
    ]


def test_agent_production_get_run_reconciles_stale_running_status(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    project_dir = init_project_files(file_manager, "demo")
    old_time = (datetime.now(UTC) - timedelta(minutes=10)).isoformat()
    stale_run = {
        "run_id": "run_stale",
        "project_name": "demo",
        "mode": "chapter_range",
        "status": "running",
        "start_chapter_no": 1,
        "end_chapter_no": 2,
        "current_chapter_no": 2,
        "skip_existing": True,
        "continue_on_error": False,
        "chapters": [
            {"chapter_no": 1, "status": "succeeded"},
            {"chapter_no": 2, "status": "running", "stage": "generating"},
        ],
        "errors": [],
        "summary": {"total": 2, "succeeded": 1, "skipped": 0, "failed": 0},
        "created_at": old_time,
        "heartbeat_at": old_time,
        "updated_at": old_time,
        "finished_at": None,
    }
    file_manager.write_text(project_dir / "runs" / "run_stale.json", json.dumps(stale_run, ensure_ascii=False, indent=2))

    run = AgentProductionService(ProductionFakeDirector(file_manager)).get_run("demo", "run_stale")

    assert run["status"] == "failed"
    assert run["finished_at"] is not None
    assert run["errors"][-1]["type"] == "AbandonedRunError"
    assert run["chapters"][-1]["status"] == "failed"
    assert run["summary"] == {"total": 2, "succeeded": 1, "skipped": 0, "failed": 1}
    assert run["heartbeat_at"] == old_time


def test_agent_production_list_runs_reconciles_stale_generic_running_run(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    project_dir = init_project_files(file_manager, "demo")
    old_time = (datetime.now(UTC) - timedelta(minutes=10)).isoformat()
    stale_run = {
        "run_id": "optimize_1",
        "command": "optimize-chapter",
        "project_name": "demo",
        "status": "running",
        "payload": {"chapter_no": 3},
        "result": None,
        "error": None,
        "saved_at": old_time,
        "heartbeat_at": old_time,
        "updated_at": old_time,
    }
    file_manager.write_text(project_dir / "runs" / "optimize_1.json", json.dumps(stale_run, ensure_ascii=False, indent=2))

    runs = AgentProductionService(ProductionFakeDirector(file_manager)).list_runs("demo")

    assert runs[0]["status"] == "failed"
    assert runs[0]["error_count"] == 1
    assert runs[0]["is_stale"] is True
    assert runs[0]["last_heartbeat_at"] == old_time


def test_agent_production_recent_heartbeat_is_not_treated_as_stale(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    project_dir = init_project_files(file_manager, "demo")
    old_time = (datetime.now(UTC) - timedelta(minutes=10)).isoformat()
    fresh_heartbeat = datetime.now(UTC).isoformat()
    run_data = {
        "run_id": "run_alive",
        "project_name": "demo",
        "mode": "chapter_range",
        "status": "running",
        "start_chapter_no": 1,
        "end_chapter_no": 1,
        "current_chapter_no": 1,
        "skip_existing": True,
        "continue_on_error": False,
        "chapters": [{"chapter_no": 1, "status": "running", "stage": "generating"}],
        "errors": [],
        "summary": {"total": 1, "succeeded": 0, "skipped": 0, "failed": 0},
        "created_at": old_time,
        "heartbeat_at": fresh_heartbeat,
        "updated_at": old_time,
        "finished_at": None,
    }
    file_manager.write_text(project_dir / "runs" / "run_alive.json", json.dumps(run_data, ensure_ascii=False, indent=2))

    run = AgentProductionService(ProductionFakeDirector(file_manager)).get_run("demo", "run_alive")

    assert run["status"] == "running"
    assert run["errors"] == []
    summary = AgentProductionService(ProductionFakeDirector(file_manager)).list_runs("demo")[0]
    assert summary["is_stale"] is False
    assert summary["last_heartbeat_at"] == fresh_heartbeat


@pytest.mark.asyncio
async def test_agent_production_generates_range_and_writes_run(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    init_project_files(file_manager, "demo")
    director = ProductionFakeDirector(file_manager)

    run = await AgentProductionService(director).generate_chapter_range("demo", 1, 3)

    assert run["status"] == "succeeded"
    assert run["summary"] == {"total": 3, "succeeded": 3, "skipped": 0, "failed": 0}
    assert director.generated == [1, 2, 3]
    assert (file_manager.project_dir("demo") / "runs" / f"{run['run_id']}.json").exists()


@pytest.mark.asyncio
async def test_agent_production_stops_on_first_failure(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    init_project_files(file_manager, "demo")
    director = ProductionFakeDirector(file_manager, fail_on=2)

    run = await AgentProductionService(director).generate_chapter_range("demo", 1, 4)

    assert run["status"] == "failed"
    assert director.generated == [1]
    assert [chapter["chapter_no"] for chapter in run["chapters"]] == [1, 2]
    assert run["chapters"][-1]["status"] == "failed"
    assert run["errors"][0]["chapter_no"] == 2


@pytest.mark.asyncio
async def test_agent_production_skips_existing_final_file(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    project_dir = init_project_files(file_manager, "demo")
    file_manager.write_text(project_dir / "chapters" / "chapter_001_final.md", "existing")
    director = ProductionFakeDirector(file_manager)

    run = await AgentProductionService(director).generate_chapter_range("demo", 1, 2)

    assert [chapter["status"] for chapter in run["chapters"]] == ["skipped", "succeeded"]
    assert director.generated == [2]


@pytest.mark.asyncio
async def test_agent_production_requires_initialized_project(tmp_path) -> None:
    file_manager = ProjectFileManager(str(tmp_path))
    director = ProductionFakeDirector(file_manager)

    with pytest.raises(RuntimeError, match="未初始化"):
        await AgentProductionService(director).generate_chapter_range("demo", 1, 1)
