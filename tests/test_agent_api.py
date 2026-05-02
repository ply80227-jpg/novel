import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from tempfile import TemporaryDirectory

from app.api.v1 import agent as agent_api


class FakeDeepSeekClient:
    def ensure_ready(self, db=None, role=None, allow_mock=True):
        return {"ready": True, "role": role, "mock_llm": False}


class FakeDirector:
    def __init__(self):
        from app.services.project_fs.file_manager import ProjectFileManager

        self._tmpdir = TemporaryDirectory()
        self.file_manager = ProjectFileManager(self._tmpdir.name)
        self.init_calls = []
        self.project_doc_optimize_calls = []

    async def generate_chapter(self, project_name: str, chapter_no: int) -> dict:
        return {
            "project_dir": f"projects/{project_name}",
            "chapter_no": chapter_no,
            "final_file": f"chapters/chapter_{chapter_no:03d}_final.md",
            "source_file": f"chapters/chapter_{chapter_no:03d}_draft.md",
        }

    async def init_project(self, **kwargs):
        self.init_calls.append(kwargs)
        project_dir = self.file_manager.ensure_project_structure(kwargs["project_name"])
        for filename in agent_api.AgentProductionService.REQUIRED_PROJECT_FILES:
            self.file_manager.write_text(project_dir / filename, filename)
        return {"project_dir": str(project_dir)}

    async def optimize_project_docs(self, project_name: str, rounds: int = 1) -> dict:
        self.project_doc_optimize_calls.append({"project_name": project_name, "rounds": rounds})
        return {"review_pass": True, "final_score": 88, "rounds": [{"round_no": 1, "score": 88}]}

    def get_chapter_details(self, project_name: str, chapter_no: int) -> dict:
        return {"chapter_no": chapter_no, "chapter_files": [], "reviews": [], "final_content": "", "review_pass": False, "final_ready": False, "final_score": None}


def init_project_files(director: FakeDirector, project_name: str) -> None:
    project_dir = director.file_manager.ensure_project_structure(project_name)
    for filename in agent_api.AgentProductionService.REQUIRED_PROJECT_FILES:
        director.file_manager.write_text(project_dir / filename, filename)


def test_export_agent_project_returns_zip(monkeypatch) -> None:
    director = FakeDirector()
    project_dir = director.file_manager.ensure_project_structure("demo")
    director.file_manager.write_text(project_dir / "idea.txt", "idea")

    monkeypatch.setattr(agent_api, "build_director", lambda: director)

    response = agent_api.export_agent_project("demo")

    assert response.media_type == "application/zip"
    assert "demo-agent-export.zip" in response.headers["Content-Disposition"]


@pytest.mark.asyncio
async def test_generate_agent_chapter_range_returns_ordered_chapters(monkeypatch) -> None:
    director = FakeDirector()
    init_project_files(director, "demo")
    scheduled = []

    monkeypatch.setattr(agent_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(agent_api, "build_role_director", lambda db: director)
    monkeypatch.setattr(agent_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)

    response = await agent_api.generate_agent_chapter_range(
        agent_api.AgentChapterRangeGenerateRequest(
            project_name="demo",
            start_chapter_no=2,
            end_chapter_no=4,
            auto_init=False,
        ),
        db=None,
    )

    assert response["project_name"] == "demo"
    assert response["status"] == "running"
    assert response["run_id"]
    assert len(scheduled) == 1

    await scheduled[0]
    run = agent_api.AgentProductionService(director).get_run("demo", response["run_id"])

    assert [chapter["chapter_no"] for chapter in run["chapters"]] == [2, 3, 4]
    assert run["status"] == "succeeded"


@pytest.mark.asyncio
async def test_generate_agent_chapter_range_auto_initializes_missing_project(monkeypatch) -> None:
    director = FakeDirector()
    scheduled = []

    monkeypatch.setattr(agent_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(agent_api, "build_role_director", lambda db: director)
    monkeypatch.setattr(agent_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)

    response = await agent_api.generate_agent_chapter_range(
        agent_api.AgentChapterRangeGenerateRequest(
            project_name="auto-demo",
            start_chapter_no=1,
            end_chapter_no=1,
            idea="少年追查灭门真相",
        ),
        db=None,
    )

    assert response["status"] == "running"
    assert len(scheduled) == 1

    await scheduled[0]

    assert director.init_calls
    assert director.init_calls[0]["project_name"] == "auto-demo"
    assert director.init_calls[0]["idea"] == "少年追查灭门真相"


@pytest.mark.asyncio
async def test_generate_agent_chapter_range_rejects_invalid_range() -> None:
    with pytest.raises(ValidationError) as exc_info:
        agent_api.AgentChapterRangeGenerateRequest(
            project_name="demo",
            start_chapter_no=4,
            end_chapter_no=2,
        )

    assert "章节范围不合法" in str(exc_info.value)


def test_agent_request_schema_rejects_blank_project_name() -> None:
    with pytest.raises(ValidationError) as exc_info:
        agent_api.AgentChapterGenerateRequest(project_name="  ", chapter_no=1)

    assert "项目名称不能为空" in str(exc_info.value)


def test_agent_request_schema_rejects_unsafe_optimize_values() -> None:
    with pytest.raises(ValidationError) as exc_info:
        agent_api.AgentChapterOptimizeRangeRequest(
            project_name="demo",
            start_chapter_no=1,
            end_chapter_no=2,
            rounds=0,
            concurrency=0,
            retries=-1,
        )

    error_text = str(exc_info.value)
    assert "rounds" in error_text
    assert "concurrency" in error_text
    assert "retries" in error_text


@pytest.mark.asyncio
async def test_optimize_agent_chapter_queues_background_run(monkeypatch) -> None:
    director = FakeDirector()
    scheduled = []

    async def fake_optimize_chapter(*args, **kwargs):
        return {"chapter_no": 1, "final_ready": True, "final_score": 88, "rounds": [], "requested_rounds": 5, "completed_rounds": 1}

    monkeypatch.setattr(agent_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(agent_api, "build_role_director", lambda db: director)
    monkeypatch.setattr(agent_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)
    from app import cli as cli_module

    monkeypatch.setattr(cli_module, "optimize_chapter", fake_optimize_chapter)

    response = await agent_api.optimize_agent_chapter(
        agent_api.AgentChapterOptimizeRequest(project_name="demo", chapter_no=1, rounds=5),
        db=None,
    )

    assert response["status"] == "running"
    assert response["command"] == "optimize-chapter"
    assert len(scheduled) == 1

    await scheduled[0]
    run = agent_api.AgentProductionService(director).get_run("demo", response["run_id"])
    assert run["status"] == "completed"
    assert run["result"]["final_ready"] is True
    assert run["heartbeat_at"]
    assert run["is_stale"] is False
    assert run["last_heartbeat_at"] == run["heartbeat_at"]


@pytest.mark.asyncio
async def test_resume_agent_run_queues_background_run(monkeypatch) -> None:
    director = FakeDirector()
    scheduled = []

    async def fake_resume(*args, **kwargs):
        return {"start_chapter_no": 1, "end_chapter_no": 2, "chapters": [{"chapter_no": 2, "final_ready": True}], "errors": [], "summary": {"ready": 1, "succeeded": 1, "failed": 0}}

    monkeypatch.setattr(agent_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(agent_api, "build_role_director", lambda db: director)
    monkeypatch.setattr(agent_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)
    from app import cli as cli_module

    monkeypatch.setattr(cli_module, "resume_optimization_run", fake_resume)

    response = await agent_api.resume_agent_run(
        agent_api.AgentResumeRunRequest(project_name="demo", run_id="optimize_old"),
        db=None,
    )

    assert response["status"] == "running"
    assert response["command"] == "resume-run"
    assert len(scheduled) == 1

    await scheduled[0]
    run = agent_api.AgentProductionService(director).get_run("demo", response["run_id"])
    assert run["status"] == "completed"
    assert run["result"]["summary"]["succeeded"] == 1
    assert run["heartbeat_at"]
    assert run["is_stale"] is False
    assert run["last_heartbeat_at"] == run["heartbeat_at"]


@pytest.mark.asyncio
async def test_run_agent_pipeline_auto_initializes_and_optimizes(monkeypatch) -> None:
    director = FakeDirector()
    scheduled = []

    async def fake_optimize_range(*args, **kwargs):
        return {
            "project_name": "auto-demo",
            "start_chapter_no": 1,
            "end_chapter_no": 2,
            "status": "succeeded",
            "summary": {"total": 2, "succeeded": 2, "failed": 0, "ready": 2},
            "chapters": [
                {"chapter_no": 1, "final_ready": True, "final_score": 88, "completed_rounds": 1, "requested_rounds": 3},
                {"chapter_no": 2, "final_ready": True, "final_score": 90, "completed_rounds": 1, "requested_rounds": 3},
            ],
            "errors": [],
        }

    monkeypatch.setattr(agent_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(agent_api, "build_role_director", lambda db: director)
    monkeypatch.setattr(agent_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)
    from app import cli as cli_module

    monkeypatch.setattr(cli_module, "optimize_range", fake_optimize_range)

    response = await agent_api.run_agent_pipeline(
        agent_api.AgentPipelineRunRequest(
            project_name="auto-demo",
            idea="少年追查灭门真相",
            start_chapter_no=1,
            end_chapter_no=2,
            rounds=3,
            concurrency=2,
            retries=1,
        ),
        db=None,
    )

    assert response["status"] == "running"
    assert response["command"] == "pipeline-run"
    assert len(scheduled) == 1

    await scheduled[0]
    run = agent_api.AgentProductionService(director).get_run("auto-demo", response["run_id"])
    assert director.init_calls
    assert run["status"] == "completed"
    assert run["heartbeat_at"]
    assert run["is_stale"] is False
    assert run["last_heartbeat_at"] == run["heartbeat_at"]
    assert run["result"]["initialized"] is True
    assert director.project_doc_optimize_calls == [{"project_name": "auto-demo", "rounds": 1}]
    assert run["result"]["project_docs_optimized"] is True
    assert run["result"]["project_docs_result"]["final_score"] == 88
    assert run["result"]["summary"]["ready"] == 2
    assert run["result"]["optimization"]["status"] == "succeeded"
