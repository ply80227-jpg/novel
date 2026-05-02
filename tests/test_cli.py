from argparse import Namespace

import pytest

from app import cli
from app.services.agent.production_service import AgentProductionService
from app.services.project_fs.file_manager import ProjectFileManager


class FakeProductionService:
    def __init__(self):
        self.calls = []

    async def generate_chapter_range(self, **kwargs):
        self.calls.append(kwargs)
        return {"status": "succeeded", "chapters": [{"chapter_no": number} for number in range(kwargs["start_chapter_no"], kwargs["end_chapter_no"] + 1)]}

    def list_runs(self, project_name):
        return [{"project_name": project_name, "run_id": "run_1"}]

    def get_run(self, project_name, run_id):
        return {"project_name": project_name, "run_id": run_id}


class FakeDirector:
    def __init__(self, root):
        self.file_manager = ProjectFileManager(str(root))
        self.init_calls = []
        self.generate_calls = []
        self.revise_calls = []
        self.ready_after_round = 3
        self.chapter_states = {}

    def _state(self, chapter_no):
        return self.chapter_states.setdefault(chapter_no, {"review_count": 0, "has_final": False})

    async def init_project(self, **kwargs):
        self.init_calls.append(kwargs)
        project_dir = self.file_manager.ensure_project_structure(kwargs["project_name"])
        for filename in AgentProductionService.REQUIRED_PROJECT_FILES:
            self.file_manager.write_text(project_dir / filename, filename)
        return {"project_dir": str(project_dir)}

    async def generate_chapter(self, project_name, chapter_no):
        self.generate_calls.append((project_name, chapter_no))
        state = self._state(chapter_no)
        state["has_final"] = True
        state["review_count"] = 1
        return {"chapter_no": chapter_no, "review_pass": False, "final_ready": False, "final_score": 72}

    async def revise_chapter_with_feedback(self, project_name, chapter_no, feedback, base_file=None, review_file=None, run_review=True):
        self.revise_calls.append(
            {
                "project_name": project_name,
                "chapter_no": chapter_no,
                "feedback": feedback,
                "base_file": base_file,
                "review_file": review_file,
                "run_review": run_review,
            }
        )
        state = self._state(chapter_no)
        state["has_final"] = True
        state["review_count"] += 1
        passed = state["review_count"] >= self.ready_after_round
        return {
            "revision_file": f"chapters/chapter_{chapter_no:03d}_user_rev{state['review_count'] - 1}.md",
            "review_file": f"review_logs/chapter_{chapter_no:03d}_review_{state['review_count']}.json",
            "review": {
                "pass": passed,
                "score": 70 + state["review_count"],
                "revision_focus": ["强化冲突"],
                "issues": [{"fix_action": "压缩铺垫", "problem": "节奏慢", "severity": "medium"}],
            },
            "final_content": "content",
        }

    def get_chapter_details(self, project_name, chapter_no):
        state = self._state(chapter_no)
        reviews = []
        for index in range(1, state["review_count"] + 1):
            passed = index >= self.ready_after_round
            reviews.append(
                {
                    "file": f"review_logs/chapter_{chapter_no:03d}_review_{index}.json",
                    "content": {
                        "pass": passed,
                        "score": 70 + index,
                        "revision_focus": ["强化冲突"],
                        "issues": [{"fix_action": "压缩铺垫", "problem": "节奏慢", "severity": "medium"}],
                    },
                }
            )
        return {
            "chapter_no": chapter_no,
            "chapter_files": [],
            "reviews": reviews,
            "final_content": "content" if state["has_final"] else "",
            "review_pass": state["review_count"] >= self.ready_after_round,
            "final_ready": state["review_count"] >= self.ready_after_round,
            "final_score": 70 + state["review_count"] if state["review_count"] else None,
        }

    def list_project_files(self, project_name):
        return ["idea.txt"]

    def reset_project(self, project_name):
        return {"project_name": project_name, "reset": True}


class FlakyDirector(FakeDirector):
    def __init__(self, root):
        super().__init__(root)
        self.fail_generate_once = set()

    async def generate_chapter(self, project_name, chapter_no):
        if chapter_no in self.fail_generate_once:
            self.fail_generate_once.remove(chapter_no)
            raise RuntimeError("temporary writer failure")
        return await super().generate_chapter(project_name, chapter_no)


def test_build_parser_sets_optimize_default_rounds():
    args = cli.build_parser().parse_args(["optimize-chapter", "demo", "1"])

    assert args.command == "optimize-chapter"
    assert args.rounds == 5
    assert args.skip_generate_if_missing is False


def test_build_parser_sets_optimize_range_defaults():
    args = cli.build_parser().parse_args(["optimize-range", "demo", "1", "3"])

    assert args.command == "optimize-range"
    assert args.rounds == 5
    assert args.concurrency == 1
    assert args.format == "json"
    assert args.progress is False


def test_build_parser_sets_resume_run_defaults():
    args = cli.build_parser().parse_args(["resume-run", "demo", "run_1"])

    assert args.command == "resume-run"
    assert args.format == "json"
    assert args.progress is False


@pytest.mark.asyncio
async def test_execute_cli_command_auto_inits_generate_range(tmp_path):
    director = FakeDirector(tmp_path)
    service = FakeProductionService()
    args = Namespace(
        command="generate-range",
        project_name="demo",
        start_chapter_no=1,
        end_chapter_no=3,
        idea="少年追查灭门真相",
        genre="玄幻",
        target_audience=None,
        style_hint=None,
        continue_on_error=True,
        no_skip_existing=False,
        no_auto_init=False,
    )

    result = await cli.execute_cli_command(args, director, service)

    assert director.init_calls
    assert service.calls[0]["skip_existing"] is True
    assert service.calls[0]["continue_on_error"] is True
    assert [chapter["chapter_no"] for chapter in result["chapters"]] == [1, 2, 3]


@pytest.mark.asyncio
async def test_optimize_chapter_runs_until_final_ready(tmp_path):
    director = FakeDirector(tmp_path)

    result = await cli.optimize_chapter(director, "demo", 1, rounds=5, feedback="加强结尾钩子")

    assert director.generate_calls == [("demo", 1)]
    assert len(director.revise_calls) == 2
    assert result["stopped_reason"] == "final_ready"
    assert result["completed_rounds"] == 2
    assert result["final_ready"] is True
    assert "加强结尾钩子" in director.revise_calls[0]["feedback"]


@pytest.mark.asyncio
async def test_optimize_range_collects_chapter_results(tmp_path):
    director = FakeDirector(tmp_path)

    result = await cli.optimize_range(director, "demo", 1, 2, rounds=5, feedback="强化冲突", concurrency=2)

    assert result["status"] == "succeeded"
    assert result["concurrency"] == 2
    assert result["summary"]["succeeded"] == 2
    assert result["summary"]["ready"] == 2
    assert [chapter["chapter_no"] for chapter in result["chapters"]] == [1, 2]


@pytest.mark.asyncio
async def test_optimize_chapter_retries_generation(tmp_path):
    director = FlakyDirector(tmp_path)
    director.fail_generate_once.add(1)
    progress_events = []

    result = await cli.optimize_chapter(director, "demo", 1, rounds=5, retries=1, progress_callback=progress_events.append)

    assert result["final_ready"] is True
    retry_events = [event for event in progress_events if event.get("event") == "retry_scheduled"]
    assert retry_events
    assert retry_events[0]["stage"] == "generate"


def test_render_report_for_optimize_range_summary():
    report = cli.render_report(
        {
            "project_name": "demo",
            "start_chapter_no": 1,
            "end_chapter_no": 2,
            "status": "partial",
            "concurrency": 3,
            "summary": {"ready": 1, "succeeded": 1, "failed": 1},
            "chapters": [{"chapter_no": 1, "final_ready": True, "completed_rounds": 2, "requested_rounds": 5, "final_score": 88}],
            "errors": [{"chapter_no": 2, "type": "RuntimeError", "message": "writer timeout"}],
        }
    )

    assert "Range: 1-2" in report
    assert "concurrency=3" in report
    assert "Chapter 1: READY score=88" in report
    assert "Failure Reasons:" in report
    assert "Chapter 2: ERROR RuntimeError writer timeout" in report


def test_render_markdown_for_optimize_range_summary():
    markdown = cli.render_markdown(
        {
            "project_name": "demo",
            "start_chapter_no": 1,
            "end_chapter_no": 2,
            "status": "partial",
            "concurrency": 2,
            "retries": 1,
            "chapters": [{"chapter_no": 1, "final_ready": True, "completed_rounds": 2, "requested_rounds": 5, "final_score": 88}],
            "errors": [{"chapter_no": 2, "type": "RuntimeError", "message": "writer timeout"}],
        }
    )

    assert "# Range Optimization Report" in markdown
    assert "- Concurrency: `2`" in markdown
    assert "## Failure Reasons" in markdown


@pytest.mark.asyncio
async def test_run_cli_prints_progress_and_report(monkeypatch, tmp_path, capsys):
    director = FakeDirector(tmp_path)

    monkeypatch.setattr(cli, "ensure_cli_ready", lambda command, args: None)
    monkeypatch.setattr(cli, "build_cli_director", lambda: director)

    await cli.run_cli(["optimize-chapter", "demo", "1", "--progress", "--format", "report"])

    captured = capsys.readouterr().out
    assert "[chapter 1] start optimization" in captured
    assert "[chapter 1] round 1 start" in captured
    assert "Project: demo" in captured
    assert "Status: READY" in captured


@pytest.mark.asyncio
async def test_run_cli_writes_report_file(monkeypatch, tmp_path, capsys):
    director = FakeDirector(tmp_path)
    report_file = tmp_path / "reports" / "optimize.txt"

    monkeypatch.setattr(cli, "ensure_cli_ready", lambda command, args: None)
    monkeypatch.setattr(cli, "build_cli_director", lambda: director)

    await cli.run_cli(["optimize-range", "demo", "1", "2", "--format", "report", "--report-file", str(report_file), "--concurrency", "2"])

    written = report_file.read_text(encoding="utf-8")
    captured = capsys.readouterr().out
    assert "Range: 1-2" in written
    assert "Summary:" in written
    assert captured == written


@pytest.mark.asyncio
async def test_run_cli_writes_markdown_report_file(monkeypatch, tmp_path, capsys):
    director = FakeDirector(tmp_path)
    report_file = tmp_path / "reports" / "optimize.md"

    monkeypatch.setattr(cli, "ensure_cli_ready", lambda command, args: None)
    monkeypatch.setattr(cli, "build_cli_director", lambda: director)

    await cli.run_cli(["optimize-chapter", "demo", "1", "--format", "markdown", "--report-file", str(report_file)])

    written = report_file.read_text(encoding="utf-8")
    captured = capsys.readouterr().out
    assert "# Optimization Report" in written
    assert captured == written


@pytest.mark.asyncio
async def test_resume_run_retries_incomplete_chapters_only(tmp_path):
    director = FakeDirector(tmp_path)
    previous = {
        "project_name": "demo",
        "start_chapter_no": 1,
        "end_chapter_no": 3,
        "requested_rounds": 5,
        "continue_on_error": True,
        "concurrency": 2,
        "retries": 1,
        "chapters": [
            {"chapter_no": 1, "final_ready": True, "final_score": 90, "completed_rounds": 2, "requested_rounds": 5},
            {"chapter_no": 2, "final_ready": False, "final_score": 72, "completed_rounds": 5, "requested_rounds": 5},
        ],
        "errors": [{"chapter_no": 3, "type": "RuntimeError", "message": "timeout"}],
    }
    saved = cli.save_optimization_run(director, "demo", previous, "optimize-range")

    result = await cli.resume_optimization_run(director, "demo", saved["run_id"])

    rerun_chapters = [chapter for _, chapter in director.generate_calls]
    assert 1 not in rerun_chapters
    assert 2 in rerun_chapters
    assert 3 in rerun_chapters
    assert result["summary"]["succeeded"] == 2
