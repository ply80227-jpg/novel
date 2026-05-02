from pathlib import Path


class PromptLoader:
    def __init__(self, prompt_root: str = "prompts") -> None:
        self.prompt_root = Path(prompt_root)

    def load(self, category: str, filename: str) -> str:
        path = self.prompt_root / category / filename
        return path.read_text(encoding="utf-8")
