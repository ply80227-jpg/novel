import argparse
import asyncio
import json
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

from app.api.v1.agent import build_director, build_role_director
from app.db.session import SessionLocal
from app.services.agent.production_service import AgentProductionService
from app.services.llm.deepseek_client import DeepSeekClient


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Novel Agent CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init-project", help="Initialize an agent project")
    init_parser.add_argument("project_name")
    init_parser.add_argument("idea")
    init_parser.add_argument("--genre")
    init_parser.add_argument("--target-audience")
    init_parser.add_argument("--style-hint")

    chapter_parser = subparsers.add_parser("generate-chapter", help="Generate one chapter")
    chapter_parser.add_argument("project_name")
    chapter_parser.add_argument("chapter_no", type=int)

    range_parser = subparsers.add_parser("generate-range", help="Generate a chapter range")
    range_parser.add_argument("project_name")
    range_parser.add_argument("start_chapter_no", type=int)
    range_parser.add_argument("end_chapter_no", type=int)
    range_parser.add_argument("--idea")
    range_parser.add_argument("--genre")
    range_parser.add_argument("--target-audience")
    range_parser.add_argument("--style-hint")
    range_parser.add_argument("--continue-on-error", action="store_true")
    range_parser.add_argument("--no-skip-existing", action="store_true")
    range_parser.add_argument("--no-auto-init", action="store_true")

    revise_parser = subparsers.add_parser("revise-chapter", help="Revise a chapter with feedback")
    revise_parser.add_argument("project_name")
    revise_parser.add_argument("chapter_no", type=int)
    revise_parser.add_argument("feedback")
    revise_parser.add_argument("--base-file")
    revise_parser.add_argument("--review-file")
    revise_parser.add_argument("--skip-review", action="store_true")

    optimize_parser = subparsers.add_parser("optimize-chapter", help="Run iterative chapter optimization")
    optimize_parser.add_argument("project_name")
    optimize_parser.add_argument("chapter_no", type=int)
    optimize_parser.add_argument("--rounds", type=int, default=5)
    optimize_parser.add_argument("--feedback")
    optimize_parser.add_argument("--base-file")
    optimize_parser.add_argument("--review-file")
    optimize_parser.add_argument("--skip-generate-if-missing", action="store_true")
    optimize_parser.add_argument("--retries", type=int, default=0)
    optimize_parser.add_argument("--progress", action="store_true")
    optimize_parser.add_argument("--format", choices=("json", "report", "markdown"), default="json")
    optimize_parser.add_argument("--report-file")

    optimize_range_parser = subparsers.add_parser("optimize-range", help="Run iterative optimization for a chapter range")
    optimize_range_parser.add_argument("project_name")
    optimize_range_parser.add_argument("start_chapter_no", type=int)
    optimize_range_parser.add_argument("end_chapter_no", type=int)
    optimize_range_parser.add_argument("--rounds", type=int, default=5)
    optimize_range_parser.add_argument("--feedback")
    optimize_range_parser.add_argument("--skip-generate-if-missing", action="store_true")
    optimize_range_parser.add_argument("--continue-on-error", action="store_true")
    optimize_range_parser.add_argument("--concurrency", type=int, default=1)
    optimize_range_parser.add_argument("--retries", type=int, default=0)
    optimize_range_parser.add_argument("--progress", action="store_true")
    optimize_range_parser.add_argument("--format", choices=("json", "report", "markdown"), default="json")
    optimize_range_parser.add_argument("--report-file")

    resume_parser = subparsers.add_parser("resume-run", help="Resume an optimization run from saved results")
    resume_parser.add_argument("project_name")
    resume_parser.add_argument("run_id")
    resume_parser.add_argument("--rounds", type=int)
    resume_parser.add_argument("--feedback")
    resume_parser.add_argument("--continue-on-error", action="store_true")
    resume_parser.add_argument("--concurrency", type=int)
    resume_parser.add_argument("--retries", type=int)
    resume_parser.add_argument("--progress", action="store_true")
    resume_parser.add_argument("--format", choices=("json", "report", "markdown"), default="json")
    resume_parser.add_argument("--report-file")

    details_parser = subparsers.add_parser("chapter-details", help="Read generated chapter details")
    details_parser.add_argument("project_name")
    details_parser.add_argument("chapter_no", type=int)

    files_parser = subparsers.add_parser("list-files", help="List project files")
    files_parser.add_argument("project_name")

    runs_parser = subparsers.add_parser("list-runs", help="List batch production runs")
    runs_parser.add_argument("project_name")

    run_parser = subparsers.add_parser("get-run", help="Read one batch production run")
    run_parser.add_argument("project_name")
    run_parser.add_argument("run_id")

    reset_parser = subparsers.add_parser("reset-project", help="Reset generated project artifacts")
    reset_parser.add_argument("project_name")

    return parser


def build_cli_director() -> Any:
    db = SessionLocal()
    try:
        return build_role_director(db)
    except Exception:
        return build_director()
    finally:
        db.close()


def ensure_cli_ready(command: str, args: argparse.Namespace) -> None:
    if command in {"list-files", "chapter-details", "list-runs", "get-run", "reset-project"}:
        return

    llm_client = DeepSeekClient()
    db = SessionLocal()
    try:
        if command == "init-project":
            llm_client.ensure_ready(db, role="outline", allow_mock=False)
            return
        if command == "generate-chapter":
            llm_client.ensure_ready(db, role="writer", allow_mock=False)
            llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
            return
        if command == "generate-range":
            llm_client.ensure_ready(db, role="writer", allow_mock=False)
            llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
            if not args.no_auto_init:
                llm_client.ensure_ready(db, role="outline", allow_mock=False)
            return
        if command in {"revise-chapter", "optimize-chapter", "optimize-range", "resume-run"}:
            llm_client.ensure_ready(db, role="writer", allow_mock=False)
            llm_client.ensure_ready(db, role="reviewer", allow_mock=False)
            return
    finally:
        db.close()


def build_optimization_feedback(round_no: int, review: dict[str, Any] | None, custom_feedback: str | None = None) -> str:
    review = review or {}
    focus = review.get("revision_focus") or []
    issues = review.get("issues") or []
    focus_text = "；".join(str(item) for item in focus[:3]) or "优先解决最新审查的关键问题"
    issue_actions = []
    for issue in issues[:3]:
        if isinstance(issue, dict):
            action = issue.get("fix_action") or issue.get("problem") or issue.get("message")
            if action:
                issue_actions.append(str(action))
    issue_text = "；".join(issue_actions) or "继续强化节奏推进、人物一致性和章末钩子"
    base_feedback = f"开始第 {round_no} 轮优化。优先执行：{focus_text}。具体修法：{issue_text}。如已解决旧问题，继续提升可读性和追读动力，但不要破坏主线因果。"
    if custom_feedback:
        return f"{base_feedback}\n补充要求：{custom_feedback}"
    return base_feedback


async def optimize_chapter(
    director: Any,
    project_name: str,
    chapter_no: int,
    rounds: int = 5,
    feedback: str | None = None,
    base_file: str | None = None,
    review_file: str | None = None,
    generate_if_missing: bool = True,
    retries: int = 0,
    progress_callback: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    completed_rounds = []
    details = director.get_chapter_details(project_name, chapter_no)

    def emit(event: dict[str, Any]) -> None:
        if progress_callback:
            progress_callback(event)

    async def run_with_retries(action: Callable[[], Any], stage: str) -> Any:
        attempts = max(0, retries) + 1
        last_exc = None
        for attempt in range(1, attempts + 1):
            try:
                return await action()
            except Exception as exc:
                last_exc = exc
                if attempt >= attempts:
                    raise
                emit({"event": "retry_scheduled", "project_name": project_name, "chapter_no": chapter_no, "stage": stage, "attempt": attempt + 1, "message": str(exc)})
        raise last_exc  # pragma: no cover

    emit({"event": "chapter_started", "project_name": project_name, "chapter_no": chapter_no, "requested_rounds": max(0, rounds)})

    if not details.get("final_content"):
        if not generate_if_missing:
            raise FileNotFoundError(f"No final chapter content found for chapter {chapter_no}")
        emit({"event": "chapter_generating", "project_name": project_name, "chapter_no": chapter_no})
        initial = await run_with_retries(lambda: director.generate_chapter(project_name, chapter_no), "generate")
        details = director.get_chapter_details(project_name, chapter_no)
    else:
        initial = {
            "chapter_no": chapter_no,
            "review_pass": details.get("review_pass", False),
            "final_ready": details.get("final_ready", False),
            "final_score": details.get("final_score"),
        }

    if details.get("final_ready"):
        result = {
            "project_name": project_name,
            "chapter_no": chapter_no,
            "requested_rounds": max(0, rounds),
            "completed_rounds": 0,
            "stopped_reason": "already_ready",
            "initial_result": initial,
            "rounds": completed_rounds,
            "final_ready": True,
            "final_score": details.get("final_score"),
            "chapter_details": details,
        }
        emit({"event": "chapter_completed", "project_name": project_name, "chapter_no": chapter_no, "completed_rounds": 0, "final_ready": True, "stopped_reason": "already_ready"})
        return result

    for round_no in range(1, max(0, rounds) + 1):
        latest_review = details["reviews"][-1]["content"] if details.get("reviews") else None
        emit({
            "event": "round_started",
            "project_name": project_name,
            "chapter_no": chapter_no,
            "round_no": round_no,
            "latest_score": details.get("final_score"),
            "final_ready": bool(details.get("final_ready")),
        })
        async def revise_once() -> dict[str, Any]:
            return await director.revise_chapter_with_feedback(
                project_name,
                chapter_no,
                build_optimization_feedback(round_no, latest_review, feedback),
                base_file=base_file,
                review_file=review_file,
                run_review=True,
            )

        result = await run_with_retries(revise_once, f"round_{round_no}")
        round_summary = {
            "round_no": round_no,
            "revision_file": result.get("revision_file"),
            "review_file": result.get("review_file"),
            "review_pass": bool(result.get("review", {}).get("pass")) if result.get("review") else False,
            "final_score": result.get("review", {}).get("score") if result.get("review") else None,
        }
        completed_rounds.append(round_summary)
        details = director.get_chapter_details(project_name, chapter_no)
        emit({
            "event": "round_completed",
            "project_name": project_name,
            "chapter_no": chapter_no,
            "round_no": round_no,
            "review_pass": round_summary["review_pass"],
            "final_score": round_summary["final_score"],
            "final_ready": bool(details.get("final_ready")),
        })
        if details.get("final_ready"):
            final_result = {
                "project_name": project_name,
                "chapter_no": chapter_no,
                "requested_rounds": max(0, rounds),
                "completed_rounds": len(completed_rounds),
                "stopped_reason": "final_ready",
                "initial_result": initial,
                "rounds": completed_rounds,
                "final_ready": True,
                "final_score": details.get("final_score"),
                "chapter_details": details,
            }
            emit({"event": "chapter_completed", "project_name": project_name, "chapter_no": chapter_no, "completed_rounds": len(completed_rounds), "final_ready": True, "stopped_reason": "final_ready"})
            return final_result

    final_result = {
        "project_name": project_name,
        "chapter_no": chapter_no,
        "requested_rounds": max(0, rounds),
        "completed_rounds": len(completed_rounds),
        "stopped_reason": "round_limit_reached",
        "initial_result": initial,
        "rounds": completed_rounds,
        "final_ready": bool(details.get("final_ready")),
        "final_score": details.get("final_score"),
        "chapter_details": details,
    }
    emit({"event": "chapter_completed", "project_name": project_name, "chapter_no": chapter_no, "completed_rounds": len(completed_rounds), "final_ready": bool(details.get("final_ready")), "stopped_reason": "round_limit_reached"})
    return final_result


async def optimize_range(
    director: Any,
    project_name: str,
    start_chapter_no: int,
    end_chapter_no: int,
    chapter_numbers: list[int] | None = None,
    rounds: int = 5,
    feedback: str | None = None,
    generate_if_missing: bool = True,
    continue_on_error: bool = False,
    concurrency: int = 1,
    retries: int = 0,
    progress_callback: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    if start_chapter_no < 1 or end_chapter_no < start_chapter_no:
        raise ValueError("Invalid chapter range")
    if concurrency < 1:
        raise ValueError("Concurrency must be at least 1")

    chapters: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    stop_event = asyncio.Event()
    semaphore = asyncio.Semaphore(concurrency)

    def emit(event: dict[str, Any]) -> None:
        if progress_callback:
            progress_callback(event)

    async def optimize_one(chapter_no: int) -> tuple[str, dict[str, Any]]:
        if stop_event.is_set():
            return "skipped", {"chapter_no": chapter_no, "type": "Cancelled", "message": "Skipped after earlier failure."}
        try:
            async with semaphore:
                if stop_event.is_set():
                    return "skipped", {"chapter_no": chapter_no, "type": "Cancelled", "message": "Skipped after earlier failure."}
                chapter_result = await optimize_chapter(
                    director,
                    project_name,
                    chapter_no,
                    rounds=rounds,
                    feedback=feedback,
                    generate_if_missing=generate_if_missing,
                    retries=retries,
                    progress_callback=progress_callback,
                )
                return "succeeded", chapter_result
        except Exception as exc:
            error = {"chapter_no": chapter_no, "type": exc.__class__.__name__, "message": str(exc)}
            if not continue_on_error:
                stop_event.set()
            return "failed", error

    emit({
        "event": "range_started",
        "project_name": project_name,
        "start_chapter_no": start_chapter_no,
        "end_chapter_no": end_chapter_no,
        "requested_rounds": max(0, rounds),
        "concurrency": concurrency,
    })
    target_chapters = chapter_numbers or list(range(start_chapter_no, end_chapter_no + 1))
    tasks = [asyncio.create_task(optimize_one(chapter_no)) for chapter_no in target_chapters]
    results = await asyncio.gather(*tasks)
    for status, payload in results:
        if status == "succeeded":
            chapters.append(payload)
        elif status == "failed":
            errors.append(payload)
            emit({"event": "chapter_failed", "project_name": project_name, "chapter_no": payload["chapter_no"], "error": payload})

    chapters.sort(key=lambda item: int(item.get("chapter_no") or 0))
    errors.sort(key=lambda item: int(item.get("chapter_no") or 0))
    summary = {
        "total": end_chapter_no - start_chapter_no + 1,
        "succeeded": len(chapters),
        "failed": len(errors),
        "ready": sum(1 for chapter in chapters if chapter.get("final_ready")),
    }
    status = "succeeded" if not errors else "partial" if chapters else "failed"
    result = {
        "project_name": project_name,
        "start_chapter_no": start_chapter_no,
        "end_chapter_no": end_chapter_no,
        "requested_rounds": max(0, rounds),
        "continue_on_error": continue_on_error,
        "concurrency": concurrency,
        "retries": max(0, retries),
        "status": status,
        "summary": summary,
        "chapters": chapters,
        "errors": errors,
    }
    emit({"event": "range_completed", "project_name": project_name, "status": status, "summary": summary})
    return result


def render_report(result: dict[str, Any]) -> str:
    if "chapter_no" in result and "rounds" in result:
        lines = [
            f"Project: {result['project_name']}",
            f"Chapter: {result['chapter_no']}",
            f"Status: {'READY' if result.get('final_ready') else 'CANDIDATE'}",
            f"Stopped: {result.get('stopped_reason')}",
            f"Completed Rounds: {result.get('completed_rounds', 0)}/{result.get('requested_rounds', 0)}",
            f"Final Score: {result.get('final_score')}",
        ]
        for round_item in result.get("rounds", []):
            lines.append(
                f"- Round {round_item['round_no']}: score={round_item.get('final_score')} pass={round_item.get('review_pass')} file={round_item.get('revision_file')}"
            )
        return "\n".join(lines)

    if "start_chapter_no" in result and "chapters" in result:
        sorted_chapters = sorted(result.get("chapters", []), key=lambda chapter: (-int(chapter.get("final_score") or 0), int(chapter.get("chapter_no") or 0)))
        sorted_errors = sorted(result.get("errors", []), key=lambda error: int(error.get("chapter_no") or 0))
        lines = [
            f"Project: {result['project_name']}",
            f"Range: {result['start_chapter_no']}-{result['end_chapter_no']}",
            f"Status: {result.get('status')}",
            f"Summary: ready={result.get('summary', {}).get('ready', 0)} succeeded={result.get('summary', {}).get('succeeded', 0)} failed={result.get('summary', {}).get('failed', 0)} concurrency={result.get('concurrency', 1)}",
        ]
        for chapter in sorted_chapters:
            lines.append(
                f"- Chapter {chapter['chapter_no']}: {'READY' if chapter.get('final_ready') else 'CANDIDATE'} score={chapter.get('final_score')} after {chapter.get('completed_rounds', 0)}/{chapter.get('requested_rounds', 0)} rounds"
            )
        if sorted_errors:
            lines.append("Failure Reasons:")
        for error in sorted_errors:
            lines.append(f"- Chapter {error['chapter_no']}: ERROR {error['type']} {error['message']}")
        return "\n".join(lines)

    return json.dumps(result, ensure_ascii=False, indent=2)


def render_markdown(result: dict[str, Any]) -> str:
    if "chapter_no" in result and "rounds" in result:
        lines = [
            f"# Optimization Report",
            f"- Project: `{result['project_name']}`",
            f"- Chapter: `{result['chapter_no']}`",
            f"- Status: `{'READY' if result.get('final_ready') else 'CANDIDATE'}`",
            f"- Stopped: `{result.get('stopped_reason')}`",
            f"- Completed Rounds: `{result.get('completed_rounds', 0)}/{result.get('requested_rounds', 0)}`",
            f"- Final Score: `{result.get('final_score')}`",
            "",
            "## Rounds",
        ]
        if result.get("rounds"):
            for round_item in result.get("rounds", []):
                lines.append(f"- Round {round_item['round_no']}: score `{round_item.get('final_score')}`, pass `{round_item.get('review_pass')}`, file `{round_item.get('revision_file')}`")
        else:
            lines.append("- No additional optimization rounds were needed.")
        return "\n".join(lines)

    if "start_chapter_no" in result and "chapters" in result:
        sorted_chapters = sorted(result.get("chapters", []), key=lambda chapter: (-int(chapter.get("final_score") or 0), int(chapter.get("chapter_no") or 0)))
        sorted_errors = sorted(result.get("errors", []), key=lambda error: int(error.get("chapter_no") or 0))
        lines = [
            "# Range Optimization Report",
            f"- Project: `{result['project_name']}`",
            f"- Range: `{result['start_chapter_no']}-{result['end_chapter_no']}`",
            f"- Status: `{result.get('status')}`",
            f"- Concurrency: `{result.get('concurrency', 1)}`",
            f"- Retries: `{result.get('retries', 0)}`",
            "",
            "## Chapters",
        ]
        for chapter in sorted_chapters:
            lines.append(f"- Chapter {chapter['chapter_no']}: `{'READY' if chapter.get('final_ready') else 'CANDIDATE'}` score `{chapter.get('final_score')}` rounds `{chapter.get('completed_rounds', 0)}/{chapter.get('requested_rounds', 0)}`")
        if sorted_errors:
            lines.extend(["", "## Failure Reasons"])
            for error in sorted_errors:
                lines.append(f"- Chapter {error['chapter_no']}: `{error['type']}` {error['message']}")
        return "\n".join(lines)

    return f"```json\n{json.dumps(result, ensure_ascii=False, indent=2)}\n```"


def _run_file_path(director: Any, project_name: str, run_id: str) -> Path:
    project_dir = director.file_manager.ensure_project_structure(project_name)
    return director.file_manager.resolve_relative_file(project_dir, f"runs/{run_id}.json")


def save_optimization_run(director: Any, project_name: str, result: dict[str, Any], command_name: str) -> dict[str, Any]:
    project_dir = director.file_manager.ensure_project_structure(project_name)
    run_id = f"optimize_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S_%f')}"
    payload = {
        "run_id": run_id,
        "command": command_name,
        "project_name": project_name,
        "saved_at": datetime.now(UTC).isoformat(),
        "result": result,
    }
    director.file_manager.write_text(project_dir / "runs" / f"{run_id}.json", json.dumps(payload, ensure_ascii=False, indent=2))
    result["run_id"] = run_id
    return result


def load_optimization_run(director: Any, project_name: str, run_id: str) -> dict[str, Any]:
    path = _run_file_path(director, project_name, run_id)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(run_id)
    return json.loads(director.file_manager.read_text(path))


async def resume_optimization_run(
    director: Any,
    project_name: str,
    run_id: str,
    rounds: int | None = None,
    feedback: str | None = None,
    continue_on_error: bool = False,
    concurrency: int | None = None,
    retries: int | None = None,
    progress_callback: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    saved = load_optimization_run(director, project_name, run_id)
    previous = saved.get("result") or {}

    if "start_chapter_no" in previous and "end_chapter_no" in previous:
        chapter_range = range(int(previous["start_chapter_no"]), int(previous["end_chapter_no"]) + 1)
        incomplete = set()
        for chapter in previous.get("chapters", []):
            if not chapter.get("final_ready"):
                incomplete.add(int(chapter["chapter_no"]))
        for error in previous.get("errors", []):
            incomplete.add(int(error["chapter_no"]))
        target_chapters = sorted(incomplete or list(chapter_range))
        if not target_chapters:
            target_chapters = list(chapter_range)
        return await optimize_range(
            director,
            project_name,
            start_chapter_no=min(target_chapters),
            end_chapter_no=max(target_chapters),
            chapter_numbers=target_chapters,
            rounds=rounds if rounds is not None else int(previous.get("requested_rounds", 5)),
            feedback=feedback,
            generate_if_missing=True,
            continue_on_error=continue_on_error or bool(previous.get("continue_on_error")),
            concurrency=concurrency if concurrency is not None else int(previous.get("concurrency", 1)),
            retries=retries if retries is not None else int(previous.get("retries", 0)),
            progress_callback=progress_callback,
        )

    return await optimize_chapter(
        director,
        project_name,
        int(previous.get("chapter_no")),
        rounds=rounds if rounds is not None else int(previous.get("requested_rounds", 5)),
        feedback=feedback,
        generate_if_missing=True,
        retries=retries if retries is not None else 0,
        progress_callback=progress_callback,
    )


def render_progress_event(event: dict[str, Any]) -> str | None:
    event_type = event.get("event")
    if event_type == "range_started":
        return f"[range] optimize chapters {event['start_chapter_no']}-{event['end_chapter_no']} concurrency={event.get('concurrency', 1)}"
    if event_type == "chapter_started":
        return f"[chapter {event['chapter_no']}] start optimization"
    if event_type == "chapter_generating":
        return f"[chapter {event['chapter_no']}] generate missing final draft"
    if event_type == "round_started":
        return f"[chapter {event['chapter_no']}] round {event['round_no']} start"
    if event_type == "round_completed":
        return f"[chapter {event['chapter_no']}] round {event['round_no']} done score={event.get('final_score')} ready={event.get('final_ready')}"
    if event_type == "retry_scheduled":
        return f"[chapter {event['chapter_no']}] retry {event.get('attempt')} stage={event.get('stage')} reason={event.get('message')}"
    if event_type == "chapter_completed":
        return f"[chapter {event['chapter_no']}] complete ready={event.get('final_ready')} reason={event.get('stopped_reason')}"
    if event_type == "chapter_failed":
        error = event.get("error") or {}
        return f"[chapter {event['chapter_no']}] failed {error.get('type')}: {error.get('message')}"
    if event_type == "range_completed":
        summary = event.get("summary") or {}
        return f"[range] complete status={event.get('status')} ready={summary.get('ready', 0)} failed={summary.get('failed', 0)}"
    return None


async def execute_cli_command(
    args: argparse.Namespace,
    director: Any,
    production_service: AgentProductionService | None = None,
) -> dict[str, Any]:
    production_service = production_service or AgentProductionService(director)

    if args.command == "init-project":
        return await director.init_project(
            project_name=args.project_name,
            idea=args.idea,
            genre=args.genre,
            target_audience=args.target_audience,
            style_hint=args.style_hint,
        )
    if args.command == "generate-chapter":
        return await director.generate_chapter(args.project_name, args.chapter_no)
    if args.command == "generate-range":
        if not args.no_auto_init and args.idea:
            project_dir = director.file_manager.project_dir(args.project_name)
            missing_project_files = [
                filename
                for filename in AgentProductionService.REQUIRED_PROJECT_FILES
                if not (project_dir / filename).exists()
            ]
            if missing_project_files:
                await director.init_project(
                    project_name=args.project_name,
                    idea=args.idea,
                    genre=args.genre,
                    target_audience=args.target_audience,
                    style_hint=args.style_hint,
                )
        return await production_service.generate_chapter_range(
            project_name=args.project_name,
            start_chapter_no=args.start_chapter_no,
            end_chapter_no=args.end_chapter_no,
            skip_existing=not args.no_skip_existing,
            continue_on_error=args.continue_on_error,
        )
    if args.command == "revise-chapter":
        return await director.revise_chapter_with_feedback(
            project_name=args.project_name,
            chapter_no=args.chapter_no,
            feedback=args.feedback,
            base_file=args.base_file,
            review_file=args.review_file,
            run_review=not args.skip_review,
        )
    if args.command == "optimize-chapter":
        result = await optimize_chapter(
            director,
            project_name=args.project_name,
            chapter_no=args.chapter_no,
            rounds=args.rounds,
            feedback=args.feedback,
            base_file=args.base_file,
            review_file=args.review_file,
            generate_if_missing=not args.skip_generate_if_missing,
            retries=args.retries,
            progress_callback=getattr(args, "progress_callback", None),
        )
        return save_optimization_run(director, args.project_name, result, args.command)
    if args.command == "optimize-range":
        result = await optimize_range(
            director,
            project_name=args.project_name,
            start_chapter_no=args.start_chapter_no,
            end_chapter_no=args.end_chapter_no,
            rounds=args.rounds,
            feedback=args.feedback,
            generate_if_missing=not args.skip_generate_if_missing,
            continue_on_error=args.continue_on_error,
            concurrency=args.concurrency,
            retries=args.retries,
            progress_callback=getattr(args, "progress_callback", None),
        )
        return save_optimization_run(director, args.project_name, result, args.command)
    if args.command == "resume-run":
        result = await resume_optimization_run(
            director,
            args.project_name,
            args.run_id,
            rounds=args.rounds,
            feedback=args.feedback,
            continue_on_error=args.continue_on_error,
            concurrency=args.concurrency,
            retries=args.retries,
            progress_callback=getattr(args, "progress_callback", None),
        )
        return save_optimization_run(director, args.project_name, result, args.command)
    if args.command == "chapter-details":
        return director.get_chapter_details(args.project_name, args.chapter_no)
    if args.command == "list-files":
        return {"files": director.list_project_files(args.project_name)}
    if args.command == "list-runs":
        return {"runs": production_service.list_runs(args.project_name)}
    if args.command == "get-run":
        return production_service.get_run(args.project_name, args.run_id)
    return director.reset_project(args.project_name)


async def run_cli(argv: list[str] | None = None, stdout: TextIO | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    ensure_cli_ready(args.command, args)
    output = stdout or sys.stdout
    if getattr(args, "progress", False):
        def progress_callback(event: dict[str, Any]) -> None:
            line = render_progress_event(event)
            if line:
                print(line, file=output)
        args.progress_callback = progress_callback
    else:
        args.progress_callback = None
    director = build_cli_director()
    result = await execute_cli_command(args, director)
    if getattr(args, "format", "json") == "report":
        rendered = render_report(result)
    elif getattr(args, "format", "json") == "markdown":
        rendered = render_markdown(result)
    else:
        rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered, file=output)
    report_file = getattr(args, "report_file", None)
    if report_file:
        report_path = Path(report_file)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(rendered + "\n", encoding="utf-8")


def main() -> None:
    asyncio.run(run_cli())


if __name__ == "__main__":
    main()
