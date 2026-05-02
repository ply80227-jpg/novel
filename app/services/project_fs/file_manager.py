import shutil
from pathlib import Path

from app.core.config import get_settings


class ProjectFileManager:
    def __init__(self, root: str | None = None) -> None:
        settings = get_settings()
        self.root = Path(root or settings.projects_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def project_slug(self, project_name: str) -> str:
        slug = "".join(char.lower() if char.isalnum() else "-" for char in project_name.strip())
        slug = "-".join(filter(None, slug.split("-")))
        return slug or "untitled-project"

    def project_dir(self, project_name: str) -> Path:
        return self.root / self.project_slug(project_name)

    def ensure_project_structure(self, project_name: str) -> Path:
        project_dir = self.project_dir(project_name)
        (project_dir / "chapters").mkdir(parents=True, exist_ok=True)
        (project_dir / "review_logs").mkdir(parents=True, exist_ok=True)
        (project_dir / "runs").mkdir(parents=True, exist_ok=True)
        return project_dir

    def write_text(self, file_path: Path, content: str) -> None:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

    def read_text(self, file_path: Path) -> str:
        return file_path.read_text(encoding="utf-8")

    def resolve_project_file(self, project_name: str, relative_path: str) -> Path:
        project_dir = self.project_dir(project_name).resolve()
        return self.resolve_relative_file(project_dir, relative_path)

    def resolve_relative_file(self, project_dir: Path, relative_path: str) -> Path:
        project_dir = project_dir.resolve()
        target = (project_dir / relative_path).resolve()
        if project_dir not in target.parents and target != project_dir:
            raise ValueError("Invalid project file path")
        return target

    def list_files(self, project_name: str) -> list[str]:
        project_dir = self.project_dir(project_name)
        if not project_dir.exists():
            return []
        return sorted(str(path.relative_to(project_dir)) for path in project_dir.rglob("*") if path.is_file())

    def reset_generated(self, project_name: str) -> dict[str, int]:
        project_dir = self.project_dir(project_name)
        deleted = {"root_files_deleted": 0, "chapter_files_deleted": 0, "review_files_deleted": 0, "run_files_deleted": 0}
        if not project_dir.exists():
            return deleted

        for filename in ["story_bible.md", "outline.md", "characters.md", "style_guide.md"]:
            path = project_dir / filename
            if path.exists():
                path.unlink()
                deleted["root_files_deleted"] += 1

        for dirname, key in [("chapters", "chapter_files_deleted"), ("review_logs", "review_files_deleted"), ("runs", "run_files_deleted")]:
            target = project_dir / dirname
            if target.exists():
                count = len([path for path in target.rglob("*") if path.is_file()])
                shutil.rmtree(target)
                target.mkdir(parents=True, exist_ok=True)
                deleted[key] += count
        return deleted
