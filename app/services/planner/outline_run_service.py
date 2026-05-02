import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.services.project_fs.file_manager import ProjectFileManager


class OutlineRunService:
    def __init__(self, file_manager: ProjectFileManager | None = None) -> None:
        self.file_manager = file_manager or ProjectFileManager()

    def create_run(self, project_title: str, command: str, payload: dict[str, Any]) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_title)
        now = self._now()
        run = {
            "run_id": f"outline_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S_%f')}",
            "command": command,
            "project_title": project_title,
            "status": "running",
            "payload": payload,
            "result": None,
            "error": None,
            "created_at": now,
            "heartbeat_at": now,
            "updated_at": now,
            "finished_at": None,
        }
        self._save_run(project_dir, run)
        return run

    def complete_run(self, project_title: str, run: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_title)
        run["status"] = "completed"
        run["result"] = result
        run["error"] = None
        run["finished_at"] = self._now()
        run["heartbeat_at"] = self._now()
        self._save_run(project_dir, run)
        return run

    def fail_run(self, project_title: str, run: dict[str, Any], exc: Exception) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_title)
        run["status"] = "failed"
        run["error"] = {"type": exc.__class__.__name__, "message": str(exc)}
        run["finished_at"] = self._now()
        run["heartbeat_at"] = self._now()
        self._save_run(project_dir, run)
        return run

    def touch_run(self, project_title: str, run: dict[str, Any]) -> dict[str, Any]:
        project_dir = self.file_manager.ensure_project_structure(project_title)
        run["heartbeat_at"] = self._now()
        self._save_run(project_dir, run)
        return run

    def list_runs(self, project_title: str) -> list[dict[str, Any]]:
        project_dir = self.file_manager.project_dir(project_title)
        runs_dir = project_dir / "runs"
        if not runs_dir.exists():
            return []
        runs = []
        for path in sorted(runs_dir.glob("outline_*.json"), reverse=True):
            runs.append(self._read_run(path))
        return runs

    def get_run(self, project_title: str, run_id: str) -> dict[str, Any]:
        project_dir = self.file_manager.project_dir(project_title)
        path = self.file_manager.resolve_relative_file(project_dir, f"runs/{run_id}.json")
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(run_id)
        return self._read_run(path)

    def _save_run(self, project_dir: Path, run: dict[str, Any]) -> None:
        run["updated_at"] = self._now()
        self.file_manager.write_text(project_dir / "runs" / f"{run['run_id']}.json", json.dumps(run, ensure_ascii=False, indent=2))

    def _read_run(self, path: Path) -> dict[str, Any]:
        return json.loads(self.file_manager.read_text(path))

    def _now(self) -> str:
        return datetime.now(UTC).isoformat()
