import pytest

from app.db.models.project import Project
from app.repositories.outline_repo import OutlineRepository
from app.schemas.outline import OutlineReviseRequest
from app.services.llm.base import BaseLLMClient
from app.services.llm.prompt_loader import PromptLoader
from app.services.planner.outline_service import OutlineService


class FakeLLM(BaseLLMClient):
    def __init__(self):
        self.prompts = []

    async def generate(self, system_prompt, user_prompt, temperature=0.7, max_tokens=2000, response_format=None):
        self.prompts.append(user_prompt)
        if "请审查以下小说总纲" in user_prompt:
            content = '{"pass":false,"score":82,"issues":[{"type":"chapter_progression","severity":"medium","message":"中段推进偏弱"}],"suggestions":["强化第5章反转"],"dimensions":{"main_causality":82},"revision_focus":["补足主角选择代价"]}'
        else:
            content = '{"story_hook":"钩子","worldview":{},"protagonist":{},"supporting_roles":[],"main_conflict":"冲突","chapter_outlines":[{"chapter_no":1}],"change_summary":["调整节奏"]}'

        class Resp:
            raw_response = {}

        Resp.content = content
        return Resp()


@pytest.mark.asyncio
async def test_outline_service(db_session, monkeypatch) -> None:
    monkeypatch.chdir("/Users/yifanwang/Desktop/demo/novel-agent")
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
    service = OutlineService(FakeLLM(), PromptLoader(), OutlineRepository(db_session))
    outline = await service.generate(project)
    assert outline.project_id == project.id
    assert outline.outline_json["story_hook"] == "钩子"
    assert outline.outline_json["project_snapshot"]["title"] == "测试书"
    assert outline.outline_json["project_snapshot"]["core_selling_points"] == "升级流"
    assert outline.outline_json["outline_review"]["score"] == 82
    assert outline.outline_json["review_suggestions"] == ["强化第5章反转"]


@pytest.mark.asyncio
async def test_outline_service_revise_creates_next_version(db_session, monkeypatch) -> None:
    monkeypatch.chdir("/Users/yifanwang/Desktop/demo/novel-agent")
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

    repo = OutlineRepository(db_session)
    repo.create(project_id=project.id, outline_json={"story_hook": "旧钩子", "chapter_outlines": []}, version=1)
    llm = FakeLLM()
    service = OutlineService(llm, PromptLoader(), repo)

    revised = await service.revise(project, {"story_hook": "旧钩子"}, "女主提前登场")

    assert revised.version == 2
    assert revised.outline_json["change_summary"] == ["调整节奏"]
    assert revised.outline_json["outline_review"]["issues"][0]["message"] == "中段推进偏弱"
    assert any("女主提前登场" in prompt for prompt in llm.prompts)


@pytest.mark.asyncio
async def test_outline_service_reviews_existing_outline(db_session, monkeypatch) -> None:
    monkeypatch.chdir("/Users/yifanwang/Desktop/demo/novel-agent")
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
    repo = OutlineRepository(db_session)
    outline = repo.create(project_id=project.id, outline_json={"story_hook": "旧钩子", "chapter_outlines": []}, version=1)
    service = OutlineService(FakeLLM(), PromptLoader(), repo)

    reviewed = await service.review_existing(project, outline.id, outline.outline_json)

    assert reviewed.id == outline.id
    assert reviewed.outline_json["project_snapshot"]["id"] == project.id
    assert reviewed.outline_json["outline_review"]["score"] == 82
    assert reviewed.outline_json["review_suggestions"] == ["强化第5章反转"]


def test_outline_revise_request_rejects_blank_feedback() -> None:
    with pytest.raises(ValueError):
        OutlineReviseRequest(project_id=1, feedback="   ")
