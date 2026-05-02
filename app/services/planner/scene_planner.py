class ScenePlanner:
    def build_scene_targets(self, chapter_plan: dict) -> list[dict]:
        return chapter_plan.get("scenes", [])
