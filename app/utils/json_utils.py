import json
from typing import Any


def parse_json_maybe(text: str, default: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        for candidate in _extract_json_objects(text):
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                continue
    return default or {}


def coerce_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "yes", "y", "1", "pass", "passed"}:
            return True
        if normalized in {"false", "no", "n", "0", "fail", "failed"}:
            return False
    if isinstance(value, (int, float)):
        return value != 0
    return default


def coerce_float(value: Any, default: float = 0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def coerce_int(value: Any, default: int = 0) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def coerce_list(value: Any) -> list:
    if isinstance(value, list):
        return value
    if value in (None, ""):
        return []
    return [value]


def _extract_json_objects(text: str) -> list[str]:
    objects = []
    start = None
    depth = 0
    in_string = False
    escaped = False

    for index, char in enumerate(text):
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue

        if char == '"':
            in_string = True
        elif char == "{":
            if depth == 0:
                start = index
            depth += 1
        elif char == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                objects.append(text[start : index + 1])
                start = None
    return objects
