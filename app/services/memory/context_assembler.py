from app.repositories.chapter_repo import ChapterRepository
from app.repositories.knowledge_novel_repo import KnowledgeNovelRepository
from app.repositories.memory_repo import MemoryRepository


class ContextAssembler:
    def __init__(
        self,
        chapter_repo: ChapterRepository,
        memory_repo: MemoryRepository,
        knowledge_repo: KnowledgeNovelRepository | None = None,
    ):
        self.chapter_repo = chapter_repo
        self.memory_repo = memory_repo
        self.knowledge_repo = knowledge_repo

    def assemble(self, project_id: int, outline_json: dict, chapter_plan: dict) -> dict:
        memories = self.memory_repo.list_by_project(project_id)
        recent_chapters = self.chapter_repo.list_by_project(project_id, limit=3)
        knowledge_entries = []
        if self.knowledge_repo:
            for item in self.knowledge_repo.list(limit=5):
                knowledge_entries.append(
                    {
                        "title": item.title,
                        "file_type": item.genre,
                        "source": item.source,
                        "summary": item.synopsis,
                    }
                )
        return {
            "world_rules": outline_json.get("worldview", {}),
            "character_cards": {
                "protagonist": outline_json.get("protagonist", {}),
                "supporting_roles": outline_json.get("supporting_roles", []),
            },
            "recent_chapter_summaries": [chapter.summary for chapter in reversed(recent_chapters)],
            "memory_entries": [memory.memory_json for memory in memories[:10]],
            "knowledge_reference": knowledge_entries,
            "current_chapter_goal": chapter_plan,
        }
