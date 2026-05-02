import pytest

from app.api.v1 import outlines as outline_api


class FakeDeepSeekClient:
    def ensure_ready(self, db=None, role=None, allow_mock=True):
        return {"ready": True, "role": role, "mock_llm": False}

    def resolve_runtime_config(self, db=None, role=None):
        return {"role": role}


class FakeOutline:
    def __init__(self, outline_id=1, project_id=1, version=1):
        self.id = outline_id
        self.project_id = project_id
        self.version = version
        self.outline_json = {"story_hook": "hook", "outline_review": {"score": 88}}


class FakeProject:
    def __init__(self, project_id=1, title="demo-project"):
        self.id = project_id
        self.title = title


class FakeProjectRepo:
    def get(self, project_id):
        return FakeProject(project_id=project_id)


class FakeOutlineRepo:
    def get(self, outline_id):
        return FakeOutline(outline_id=outline_id)

    def get_latest_by_project(self, project_id):
        return FakeOutline(outline_id=7, project_id=project_id)


class FakeOutlineService:
    async def generate(self, project):
        return FakeOutline(outline_id=11, project_id=project.id, version=1)

    async def revise(self, project, current_outline, feedback, preserve_existing_chapters=True):
        return FakeOutline(outline_id=12, project_id=project.id, version=2)


@pytest.mark.asyncio
async def test_generate_outline_run_queues_background_job(monkeypatch) -> None:
    scheduled = []

    monkeypatch.setattr(outline_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(outline_api, "build_outline_service", lambda db: (FakeProjectRepo(), FakeOutlineRepo(), FakeOutlineService()))
    monkeypatch.setattr(outline_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)

    response = await outline_api.generate_outline_run(outline_api.OutlineGenerateRequest(project_id=1), db=None)

    assert response["status"] == "running"
    assert response["command"] == "generate-outline"
    assert len(scheduled) == 1

    await scheduled[0]
    run = outline_api.OutlineRunService().get_run("demo-project", response["run_id"])
    assert run["status"] == "completed"
    assert run["result"]["outline"]["id"] == 11


@pytest.mark.asyncio
async def test_revise_outline_run_queues_background_job(monkeypatch) -> None:
    scheduled = []

    monkeypatch.setattr(outline_api, "DeepSeekClient", FakeDeepSeekClient)
    monkeypatch.setattr(outline_api, "build_outline_service", lambda db: (FakeProjectRepo(), FakeOutlineRepo(), FakeOutlineService()))
    monkeypatch.setattr(outline_api.asyncio, "create_task", lambda coro: scheduled.append(coro) or coro)

    response = await outline_api.revise_outline_run(
        outline_api.OutlineReviseRequest(project_id=1, feedback="强化中段节奏"),
        db=None,
    )

    assert response["status"] == "running"
    assert response["command"] == "revise-outline"
    assert len(scheduled) == 1

    await scheduled[0]
    run = outline_api.OutlineRunService().get_run("demo-project", response["run_id"])
    assert run["status"] == "completed"
    assert run["result"]["outline"]["version"] == 2
