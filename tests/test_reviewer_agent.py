import pytest

from app.agents.reviewer_agent import ReviewerAgent


class FakePromptLoader:
    def load(self, group, name):
        return "{chapter_no} {project_context} {chapter_content}"


class FakeLlmResponse:
    def __init__(self, content):
        self.content = content


class FakeLlmClient:
    def __init__(self, content):
        self.content = content

    async def generate(self, **kwargs):
        return FakeLlmResponse(self.content)


@pytest.mark.asyncio
async def test_reviewer_agent_normalizes_issue_shapes():
    reviewer = ReviewerAgent(
        FakeLlmClient(
            '{"pass": true, "score": 81, "issues": [{"type": "pace", "severity": "严重", "message": "中段拖沓"}, "钩子偏弱"], "dimensions": {"plot_consistency": 83, "ending_hook": 74}}'
        ),
        FakePromptLoader(),
    )

    result = await reviewer.review(1, {"idea.txt": "idea"}, "chapter")

    assert result["pass"] is True
    assert result["score"] == 81
    assert result["issues"][0]["dimension"] == "pace"
    assert result["issues"][0]["severity"] == "high"
    assert result["issues"][0]["problem"] == "中段拖沓"
    assert result["issues"][0]["fix_action"] == "中段拖沓"
    assert result["issues"][1]["severity"] == "medium"
    assert result["dimensions"]["plot_consistency"] == 83
    assert result["dimensions"]["ending_hook"] == 74
    assert result["dimensions"]["pace"] == 0


@pytest.mark.asyncio
async def test_reviewer_agent_defaults_invalid_payloads():
    reviewer = ReviewerAgent(FakeLlmClient('{"pass": "failed", "issues": [123, {}]}'), FakePromptLoader())

    result = await reviewer.review(1, {}, "chapter")

    assert result["pass"] is False
    assert result["score"] == 0
    assert result["issues"] == []
    assert set(result["dimensions"].keys()) == set(ReviewerAgent.DIMENSION_KEYS)
