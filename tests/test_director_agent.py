import json

import pytest

from app.agents.director_agent import DirectorAgent
from app.services.project_fs.file_manager import ProjectFileManager


class FakePlanner:
    async def generate_project_docs(self, idea, genre=None, target_audience=None, style_hint=None):
        return {
            "story_bible.md": "# Story Bible",
            "outline.md": "# Outline",
            "characters.md": "# Characters",
            "style_guide.md": "# Style Guide",
        }

    async def review_project_docs(self, idea, docs):
        return {
            "pass": False,
            "score": 72,
            "issues": [{"dimension": "outline", "severity": "medium", "problem": "主线不够清楚", "fix_action": "补强阶段目标"}],
            "suggestions": ["补强阶段目标"],
            "revision_focus": ["主线"],
        }

    async def revise_project_docs(self, idea, docs, review):
        return {filename: f"{content}\n\n优化后：主线更清楚" for filename, content in docs.items()}


class PassingProjectDocsPlanner(FakePlanner):
    async def review_project_docs(self, idea, docs):
        return {"pass": True, "score": 88, "issues": [], "suggestions": [], "revision_focus": []}


class FakeWriter:
    def __init__(self):
        self.contexts = []
        self.revisions = 0

    async def write_draft(self, chapter_no, project_context):
        self.contexts.append(project_context)
        return f"draft {chapter_no}"

    async def revise(self, chapter_no, project_context, chapter_content, review):
        self.revisions += 1
        return f"rev {self.revisions}"

    async def revise_with_feedback(self, chapter_no, project_context, chapter_content, review, feedback):
        self.revisions += 1
        return f"feedback rev {self.revisions}: {feedback} / {chapter_content}"


class FakeReviewer:
    def __init__(self):
        self.calls = 0

    async def review(self, chapter_no, project_context, chapter_content):
        self.calls += 1
        return {
            "pass": self.calls > 2,
            "score": 60 + self.calls,
            "issues": [{"dimension": "pace", "severity": "medium", "problem": "节奏问题", "why_it_matters": "拖慢阅读", "fix_action": "压缩铺垫"}],
            "dimensions": {
                "plot_consistency": 82,
                "character_consistency": 82,
                "pace": 70,
                "highlight_moments": 75,
                "ending_hook": 75,
                "prose": 76,
            },
            "revision_focus": ["压缩铺垫"],
        }


class SequenceReviewer:
    def __init__(self, reviews):
        self.reviews = list(reviews)
        self.last_review = self.reviews[-1] if self.reviews else {"pass": False, "score": 0, "issues": [], "dimensions": {}, "revision_focus": []}
        self.calls = 0

    async def review(self, chapter_no, project_context, chapter_content):
        self.calls += 1
        if self.reviews:
            self.last_review = self.reviews.pop(0)
        return self.last_review


@pytest.mark.asyncio
async def test_director_loads_continuity_context(tmp_path):
    writer = FakeWriter()
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), writer, FakeReviewer())
    project_dir = director.file_manager.ensure_project_structure("demo")
    director.file_manager.write_text(project_dir / "idea.txt", "idea")
    director.file_manager.write_text(project_dir / "story_bible.md", "bible")
    director.file_manager.write_text(project_dir / "outline.md", "outline")
    director.file_manager.write_text(project_dir / "characters.md", "characters")
    director.file_manager.write_text(project_dir / "style_guide.md", "style")
    director.file_manager.write_text(project_dir / "chapters" / "chapter_001_final.md", "first final")
    director.file_manager.write_text(
        project_dir / "review_logs" / "chapter_001_review_1.json",
        json.dumps({"pass": False, "score": 70, "issues": ["设定偏移"], "revision_focus": ["强化目标"]}, ensure_ascii=False),
    )

    await director.generate_chapter("demo", 2)

    context = writer.contexts[0]
    assert "first final" in context["previous_chapters.md"]
    assert "设定偏移" in context["recent_reviews.json"]


@pytest.mark.asyncio
async def test_director_optimizes_project_docs_and_writes_versions(tmp_path):
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), FakeWriter(), FakeReviewer())
    await director.init_project("demo", "idea")

    result = await director.optimize_project_docs("demo", rounds=1)
    project_dir = director.file_manager.project_dir("demo")

    assert result["review_pass"] is False
    assert result["final_score"] == 72
    assert (project_dir / "review_logs" / "project_docs_review_1.json").exists()
    assert (project_dir / "project_doc_versions" / "round_01" / "outline.md").exists()
    assert "优化后" in director.file_manager.read_text(project_dir / "outline.md")


@pytest.mark.asyncio
async def test_director_skips_project_doc_rewrite_when_review_passes(tmp_path):
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), PassingProjectDocsPlanner(), FakeWriter(), FakeReviewer())
    await director.init_project("demo", "idea")

    result = await director.optimize_project_docs("demo", rounds=1)
    project_dir = director.file_manager.project_dir("demo")

    assert result["review_pass"] is True
    assert result["final_score"] == 88
    assert not (project_dir / "project_doc_versions").exists()


@pytest.mark.asyncio
async def test_director_excludes_current_chapter_from_continuity_context(tmp_path):
    writer = FakeWriter()
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), writer, FakeReviewer())
    project_dir = director.file_manager.ensure_project_structure("demo")
    director.file_manager.write_text(project_dir / "chapters" / "chapter_001_final.md", "old chapter one")
    director.file_manager.write_text(project_dir / "chapters" / "chapter_002_final.md", "old chapter two")
    director.file_manager.write_text(
        project_dir / "review_logs" / "chapter_002_review_1.json",
        json.dumps({"pass": False, "score": 50, "issues": ["同章旧问题"], "revision_focus": []}, ensure_ascii=False),
    )

    await director.generate_chapter("demo", 2)

    context = writer.contexts[0]
    assert "old chapter one" in context["previous_chapters.md"]
    assert "old chapter two" not in context["previous_chapters.md"]
    assert "同章旧问题" not in context["recent_reviews.json"]


@pytest.mark.asyncio
async def test_director_honors_max_rewrite_attempts(tmp_path, monkeypatch):
    monkeypatch.setenv("MAX_REWRITE_ATTEMPTS", "1")
    from app.core.config import get_settings

    get_settings.cache_clear()
    writer = FakeWriter()
    reviewer = FakeReviewer()
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), writer, reviewer)
    await director.init_project("demo", "idea")

    await director.generate_chapter("demo", 1)

    assert writer.revisions == 1
    assert reviewer.calls == 2
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_director_reviews_once_when_max_rewrite_attempts_is_negative(tmp_path, monkeypatch):
    monkeypatch.setenv("MAX_REWRITE_ATTEMPTS", "-1")
    from app.core.config import get_settings

    get_settings.cache_clear()
    writer = FakeWriter()
    reviewer = FakeReviewer()
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), writer, reviewer)
    await director.init_project("demo", "idea")

    await director.generate_chapter("demo", 1)

    assert writer.revisions == 0
    assert reviewer.calls == 1
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_director_revise_chapter_with_feedback_updates_final(tmp_path):
    writer = FakeWriter()
    reviewer = FakeReviewer()
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), writer, reviewer)
    project_dir = director.file_manager.ensure_project_structure("demo")
    director.file_manager.write_text(project_dir / "chapters" / "chapter_001_final.md", "old final")
    director.file_manager.write_text(
        project_dir / "review_logs" / "chapter_001_review_1.json",
        json.dumps({"pass": False, "score": 70, "issues": ["节奏慢"], "revision_focus": ["提速"]}, ensure_ascii=False),
    )

    result = await director.revise_chapter_with_feedback("demo", 1, "强化结尾", run_review=True)

    assert result["revision_file"] == "chapters/chapter_001_user_rev1.md"
    assert result["final_file"] == "chapters/chapter_001_final.md"
    assert result["review_file"] == "review_logs/chapter_001_review_2.json"
    assert "强化结尾" in result["final_content"]
    assert director.file_manager.read_text(project_dir / "chapters" / "chapter_001_final.md") == result["final_content"]
    assert (project_dir / "chapters" / "chapter_001_user_rev1.md").exists()
    details = director.get_chapter_details("demo", 1)
    assert details["final_ready"] is False
    assert details["review_pass"] is False
    assert details["final_score"] == details["reviews"][-1]["content"]["score"]


@pytest.mark.asyncio
async def test_director_rejects_revision_paths_outside_project(tmp_path):
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), FakeWriter(), FakeReviewer())
    project_dir = director.file_manager.ensure_project_structure("demo")
    director.file_manager.write_text(project_dir / "chapters" / "chapter_001_final.md", "old final")
    outside = tmp_path / "outside.md"
    outside.write_text("outside", encoding="utf-8")

    with pytest.raises(ValueError):
        await director.revise_chapter_with_feedback("demo", 1, "feedback", base_file="../outside.md")


@pytest.mark.asyncio
async def test_director_rejects_review_paths_outside_project(tmp_path):
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), FakeWriter(), FakeReviewer())
    project_dir = director.file_manager.ensure_project_structure("demo")
    director.file_manager.write_text(project_dir / "chapters" / "chapter_001_final.md", "old final")
    outside = tmp_path / "outside.json"
    outside.write_text('{"pass": false}', encoding="utf-8")

    with pytest.raises(ValueError):
        await director.revise_chapter_with_feedback("demo", 1, "feedback", review_file="../outside.json")


@pytest.mark.asyncio
async def test_director_requires_rule_based_review_pass(tmp_path, monkeypatch):
    monkeypatch.setenv("MAX_REWRITE_ATTEMPTS", "0")
    from app.core.config import get_settings

    get_settings.cache_clear()
    reviewer = SequenceReviewer(
        [
            {
                "pass": True,
                "score": 88,
                "issues": [{"dimension": "ending_hook", "severity": "high", "problem": "章末钩子弱", "why_it_matters": "追读动力不足", "fix_action": "补一个明确悬念"}],
                "dimensions": {
                    "plot_consistency": 85,
                    "character_consistency": 82,
                    "pace": 80,
                    "highlight_moments": 78,
                    "ending_hook": 78,
                    "prose": 80,
                },
                "revision_focus": ["强化章末悬念"],
            }
        ]
    )
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), FakeWriter(), reviewer)
    await director.init_project("demo", "idea")

    result = await director.generate_chapter("demo", 1)

    assert result["review_pass"] is False
    assert result["final_ready"] is False
    get_settings.cache_clear()


@pytest.mark.asyncio
async def test_director_stops_when_review_does_not_improve(tmp_path, monkeypatch):
    monkeypatch.setenv("MAX_REWRITE_ATTEMPTS", "3")
    from app.core.config import get_settings

    get_settings.cache_clear()
    reviewer = SequenceReviewer(
        [
            {
                "pass": False,
                "score": 72,
                "issues": [
                    {"dimension": "pace", "severity": "high", "problem": "中段拖沓", "why_it_matters": "推进不足", "fix_action": "压缩解释段"},
                    {"dimension": "ending_hook", "severity": "medium", "problem": "结尾平", "why_it_matters": "追读弱", "fix_action": "加悬念"},
                ],
                "dimensions": {
                    "plot_consistency": 80,
                    "character_consistency": 82,
                    "pace": 68,
                    "highlight_moments": 72,
                    "ending_hook": 65,
                    "prose": 77,
                },
                "revision_focus": ["提速", "强化结尾"],
            },
            {
                "pass": False,
                "score": 72,
                "issues": [
                    {"dimension": "pace", "severity": "high", "problem": "中段依旧拖沓", "why_it_matters": "推进不足", "fix_action": "压缩解释段"},
                    {"dimension": "ending_hook", "severity": "medium", "problem": "结尾仍平", "why_it_matters": "追读弱", "fix_action": "加悬念"},
                ],
                "dimensions": {
                    "plot_consistency": 80,
                    "character_consistency": 82,
                    "pace": 68,
                    "highlight_moments": 72,
                    "ending_hook": 65,
                    "prose": 77,
                },
                "revision_focus": ["提速", "强化结尾"],
            },
        ]
    )
    writer = FakeWriter()
    director = DirectorAgent(ProjectFileManager(str(tmp_path)), FakePlanner(), writer, reviewer)
    await director.init_project("demo", "idea")

    result = await director.generate_chapter("demo", 1)

    assert reviewer.calls == 2
    assert writer.revisions == 1
    assert result["rewrite_attempts"] == 1
    get_settings.cache_clear()
