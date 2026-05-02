import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.agents.director_agent import DirectorAgent
from app.services.project_fs.file_manager import ProjectFileManager


class AgentProductionService:
    REQUIRED_PROJECT_FILES = ("idea.txt", "story_bible.md", "outline.md", "characters.md", "style_guide.md")
    STALE_RUNNING_SECONDS = 300
    HEARTBEAT_INTERVAL_SECONDS = 30

    def __init__(self, director: DirectorAgent, file_manager: ProjectFileManager | None = None) -> None:
        self.director = director
        self.file_manager = file_manager or director.file_manager

    async def generate_chapter_range(
        self,
        project_name: str,
        start_chapter_no: int,
        end_chapter_no: int,
        skip_existing: bool = True,
        continue_on_error: bool = False,
    ) -> dict[str, Any]:
        run = self.start_chapter_range(project_name, start_chapter_no, end_chapter_no, skip_existing, continue_on_error)
        return await self.execute_run(project_name, run["run_id"])

    def start_chapter_range(
        self,
        project_name: str,
        start_chapter_no: int,
        end_chapter_no: int,
        skip_existing: bool = True,
        continue_on_error: bool = False,
    ) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        run = self._new_run(project_name, start_chapter_no, end_chapter_no, skip_existing, continue_on_error)
        run["summary"] = self._build_summary(run)
        self._save_run(project_dir, run)
        return run

    async def execute_run(self, project_name: str, run_id: str) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        run = self.get_run(project_name, run_id)
        self._ensure_initialized(project_dir)
        self._touch_run(project_dir, run)
        start_chapter_no = int(run["start_chapter_no"])
        end_chapter_no = int(run["end_chapter_no"])
        skip_existing = bool(run.get("skip_existing", True))
        continue_on_error = bool(run.get("continue_on_error", False))

        for chapter_no in range(start_chapter_no, end_chapter_no + 1):
            run["current_chapter_no"] = chapter_no
            existing = self._existing_chapter_result(project_dir, chapter_no)
            if skip_existing and existing:
                run["chapters"].append(existing)
                run["summary"] = self._build_summary(run)
                self._save_run(project_dir, run)
                continue

            try:
                run["chapters"].append({"chapter_no": chapter_no, "status": "running", "stage": "generating"})
                run["summary"] = self._build_summary(run)
                self._save_run(project_dir, run)
                self._touch_run(project_dir, run)
                result = await self.director.generate_chapter(project_name, chapter_no)
                result["status"] = "succeeded"
                run["chapters"][-1] = result
                run["summary"] = self._build_summary(run)
                self._save_run(project_dir, run)
            except Exception as exc:
                error = {
                    "chapter_no": chapter_no,
                    "stage": "generating",
                    "message": str(exc),
                    "type": exc.__class__.__name__,
                }
                run["chapters"][-1] = {"chapter_no": chapter_no, "status": "failed", "error": error}
                run["errors"].append(error)
                run["status"] = "failed"
                run["summary"] = self._build_summary(run)
                self._save_run(project_dir, run)
                if not continue_on_error:
                    break

        if not run["errors"]:
            run["status"] = "succeeded"
        elif continue_on_error and any(chapter.get("status") == "succeeded" for chapter in run["chapters"]):
            run["status"] = "partial"
        run["summary"] = self._build_summary(run)
        run["finished_at"] = self._now()
        self._save_run(project_dir, run)
        return run

    def fail_run(
        self,
        project_name: str,
        run_id: str,
        exc: Exception,
        stage: str = "initializing",
        chapter_no: int | None = None,
    ) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_name)
        run = self.get_run(project_name, run_id)
        error = {
            "chapter_no": chapter_no,
            "stage": stage,
            "message": str(exc),
            "type": exc.__class__.__name__,
        }
        run["status"] = "failed"
        run["current_chapter_no"] = chapter_no
        run["errors"].append(error)
        run["summary"] = self._build_summary(run)
        run["finished_at"] = self._now()
        self._save_run(project_dir, run)
        return run

    def touch_run(self, project_name: str, run_id: str) -> dict[str, Any]:
        project_dir = self.file_manager.project_dir(project_name)
        path = self.file_manager.resolve_relative_file(project_dir, f"runs/{run_id}.json")
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(run_id)
        run = self._read_run(path)
        return self._touch_run(project_dir, run)

    def list_runs(self, project_name: str) -> list[dict[str, Any]]:
        project_dir = self.file_manager.project_dir(project_name)
        runs_dir = project_dir / "runs"
        if not runs_dir.exists():
            return []
        runs = []
        for path in sorted(runs_dir.glob("*.json"), reverse=True):
            run = self._reconcile_run_state(project_dir, self._read_run(path))
            runs.append(self._summarize_run(run))
        return runs

    def get_run(self, project_name: str, run_id: str) -> dict[str, Any]:
        project_dir = self.file_manager.project_dir(project_name)
        path = self.file_manager.resolve_relative_file(project_dir, f"runs/{run_id}.json")
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(run_id)
        run = self._reconcile_run_state(project_dir, self._read_run(path))
        return self._attach_run_status(run)

    def _ensure_initialized(self, project_dir: Path) -> None:
        missing = [filename for filename in self.REQUIRED_PROJECT_FILES if not (project_dir / filename).exists()]
        if missing:
            raise RuntimeError(f"Agent 项目未初始化或文件不完整，缺少：{', '.join(missing)}")

    def _existing_chapter_result(self, project_dir: Path, chapter_no: int) -> dict[str, Any] | None:
        chapter_prefix = f"chapter_{chapter_no:03d}"
        final_path = project_dir / "chapters" / f"{chapter_prefix}_final.md"
        if not final_path.exists():
            return None
        review_files = sorted(str(path.relative_to(project_dir)) for path in (project_dir / "review_logs").glob(f"{chapter_prefix}_review_*.json"))
        return {
            "chapter_no": chapter_no,
            "status": "skipped",
            "reason": "final_file_exists",
            "final_file": str(final_path.relative_to(project_dir)),
            "review_files": review_files,
        }

    def _new_run(
        self,
        project_name: str,
        start_chapter_no: int,
        end_chapter_no: int,
        skip_existing: bool,
        continue_on_error: bool,
    ) -> dict[str, Any]:
        now = self._now()
        run_id = f"run_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S_%f')}"
        return {
            "run_id": run_id,
            "project_name": project_name,
            "mode": "chapter_range",
            "status": "running",
            "start_chapter_no": start_chapter_no,
            "end_chapter_no": end_chapter_no,
            "current_chapter_no": None,
            "skip_existing": skip_existing,
            "continue_on_error": continue_on_error,
            "chapters": [],
            "errors": [],
            "summary": {},
            "created_at": now,
            "heartbeat_at": now,
            "updated_at": now,
            "finished_at": None,
        }

    def _build_summary(self, run: dict[str, Any]) -> dict[str, int]:
        chapters = run.get("chapters", [])
        return {
            "total": int(run["end_chapter_no"] - run["start_chapter_no"] + 1),
            "succeeded": sum(1 for chapter in chapters if chapter.get("status") == "succeeded"),
            "skipped": sum(1 for chapter in chapters if chapter.get("status") == "skipped"),
            "failed": sum(1 for chapter in chapters if chapter.get("status") == "failed"),
        }

    def _save_run(self, project_dir: Path, run: dict[str, Any]) -> None:
        run["updated_at"] = self._now()
        self.file_manager.write_text(project_dir / "runs" / f"{run['run_id']}.json", json.dumps(run, ensure_ascii=False, indent=2))

    def _touch_run(self, project_dir: Path, run: dict[str, Any]) -> dict[str, Any]:
        run["heartbeat_at"] = self._now()
        self._save_run(project_dir, run)
        return run

    def _read_run(self, path: Path) -> dict[str, Any]:
        return json.loads(self.file_manager.read_text(path))

    def _reconcile_run_state(self, project_dir: Path, run: dict[str, Any]) -> dict[str, Any]:
        if run.get("status") != "running" or not self._is_stale(run):
            return run

        error = {
            "chapter_no": run.get("current_chapter_no"),
            "stage": "background_task_lost",
            "message": "后台任务未完成，可能因服务重启或进程退出而中断。",
            "type": "AbandonedRunError",
        }
        run["status"] = "failed"
        run["finished_at"] = self._now()
        run.setdefault("errors", []).append(error)
        run["heartbeat_at"] = run.get("heartbeat_at") or run.get("updated_at")

        chapters = run.get("chapters")
        if isinstance(chapters, list):
            for index, chapter in enumerate(chapters):
                if chapter.get("status") == "running":
                    chapters[index] = {
                        "chapter_no": chapter.get("chapter_no") or run.get("current_chapter_no"),
                        "status": "failed",
                        "error": error,
                    }
                    break
            if "start_chapter_no" in run and "end_chapter_no" in run:
                run["summary"] = self._build_summary(run)

        self._save_run(project_dir, run)
        return run

    def _is_stale(self, run: dict[str, Any]) -> bool:
        last_heartbeat = self._parse_iso_datetime(run.get("heartbeat_at") or run.get("updated_at"))
        if last_heartbeat is None:
            return True
        age = datetime.now(UTC) - last_heartbeat
        return age.total_seconds() >= self.STALE_RUNNING_SECONDS

    def _parse_iso_datetime(self, value: Any) -> datetime | None:
        if not value or not isinstance(value, str):
            return None
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError:
            return None
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=UTC)
        return parsed.astimezone(UTC)

    def _summarize_run(self, run: dict[str, Any]) -> dict[str, Any]:
        result = run.get("result") if isinstance(run.get("result"), dict) else {}
        optimization = result.get("optimization") if isinstance(result.get("optimization"), dict) else result
        payload = run.get("payload") if isinstance(run.get("payload"), dict) else {}
        summary = result.get("summary") or optimization.get("summary") or run.get("summary") or {}
        chapters = optimization.get("chapters") if isinstance(optimization.get("chapters"), list) else run.get("chapters", [])
        status_fields = self._status_fields(run)
        errors = optimization.get("errors") if isinstance(optimization.get("errors"), list) else run.get("errors", [])
        latest_chapter = None
        for chapter in chapters:
            if chapter.get("chapter_no"):
                latest_chapter = chapter

        return {
            "run_id": run.get("run_id"),
            "command": run.get("command") or run.get("mode"),
            "project_name": run.get("project_name"),
            "status": run.get("status"),
            "saved_at": run.get("saved_at"),
            "created_at": run.get("created_at"),
            "heartbeat_at": status_fields["heartbeat_at"],
            "last_heartbeat_at": status_fields["last_heartbeat_at"],
            "updated_at": run.get("updated_at"),
            "finished_at": run.get("finished_at"),
            "payload": payload,
            "start_chapter_no": optimization.get("start_chapter_no") or run.get("start_chapter_no") or payload.get("start_chapter_no"),
            "end_chapter_no": optimization.get("end_chapter_no") or run.get("end_chapter_no") or payload.get("end_chapter_no"),
            "chapter_no": optimization.get("chapter_no") or payload.get("chapter_no"),
            "current_chapter_no": run.get("current_chapter_no"),
            "summary": summary,
            "initialized": result.get("initialized"),
            "latest_chapter_no": latest_chapter.get("chapter_no") if latest_chapter else None,
            "latest_final_ready": latest_chapter.get("final_ready") if latest_chapter else optimization.get("final_ready"),
            "latest_final_score": latest_chapter.get("final_score") if latest_chapter else optimization.get("final_score"),
            "error": run.get("error"),
            "error_count": len(errors),
            "is_stale": status_fields["is_stale"],
        }

    def _attach_run_status(self, run: dict[str, Any]) -> dict[str, Any]:
        return {**run, **self._status_fields(run)}

    def _status_fields(self, run: dict[str, Any]) -> dict[str, Any]:
        heartbeat_at = run.get("heartbeat_at")
        errors = run.get("errors") if isinstance(run.get("errors"), list) else []
        is_stale = run.get("status") == "failed" and any(error.get("type") == "AbandonedRunError" for error in errors)
        return {
            "heartbeat_at": heartbeat_at,
            "last_heartbeat_at": heartbeat_at,
            "is_stale": is_stale,
        }

    def _now(self) -> str:
        return datetime.now(UTC).isoformat()
