from app.utils.json_utils import coerce_bool, coerce_float, coerce_int, coerce_list, parse_json_maybe


def test_parse_json_maybe_uses_first_valid_object_without_greedy_capture() -> None:
    text = 'prefix {"pass": false, "message": "}"} middle {"pass": true}'

    assert parse_json_maybe(text) == {"pass": False, "message": "}"}


def test_parse_json_maybe_skips_invalid_embedded_object() -> None:
    text = 'prefix {invalid} middle {"score": "82"}'

    assert parse_json_maybe(text) == {"score": "82"}


def test_json_coercion_helpers_normalize_llm_values() -> None:
    assert coerce_bool("false") is False
    assert coerce_bool("passed") is True
    assert coerce_int("86.7") == 86
    assert coerce_float("92.5") == 92.5
    assert coerce_list("single issue") == ["single issue"]
    assert coerce_list(None) == []
