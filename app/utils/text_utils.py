def truncate_text(value: str, limit: int = 1200) -> str:
    return value if len(value) <= limit else value[:limit] + "..."
