from types import SimpleNamespace

import pytest

from app.services.llm.deepseek_client import DeepSeekClient


class MockResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return {"choices": [{"message": {"content": '{"ok": true}'}}]}


class InvalidShapeResponse(MockResponse):
    def json(self) -> dict:
        return {"unexpected": True}


class MockAsyncClient:
    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return None

    async def post(self, *args, **kwargs):
        return MockResponse()


class InvalidShapeAsyncClient(MockAsyncClient):
    async def post(self, *args, **kwargs):
        return InvalidShapeResponse()


@pytest.mark.asyncio
async def test_deepseek_generate(monkeypatch) -> None:
    monkeypatch.setattr("app.services.llm.deepseek_client.httpx.AsyncClient", MockAsyncClient)
    client = DeepSeekClient(
        runtime_config={
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "base_url": "https://api.deepseek.com",
            "api_key": "test-key",
            "mock_llm": False,
            "temperature": 0.7,
            "max_tokens": 2000,
        }
    )
    client.settings = SimpleNamespace(
        deepseek_model="deepseek-chat",
        llm_timeout_seconds=10,
        deepseek_base_url="https://api.deepseek.com",
        deepseek_api_key="test-key",
    )
    result = await client.generate("sys", "user")
    assert result.content == '{"ok": true}'


def test_deepseek_status_rejects_placeholder_api_key() -> None:
    client = DeepSeekClient(
        runtime_config={
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "base_url": "https://api.deepseek.com",
            "api_key": "your_api_key",
            "mock_llm": False,
            "temperature": 0.7,
            "max_tokens": 2000,
        }
    )

    status = client.get_runtime_status()
    assert status["ready"] is False
    assert status["has_api_key"] is False
    with pytest.raises(RuntimeError, match="模型未配置"):
        client.ensure_ready()


def test_deepseek_status_allows_mock_without_api_key() -> None:
    client = DeepSeekClient(
        runtime_config={
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "base_url": "https://api.deepseek.com",
            "api_key": "",
            "mock_llm": True,
            "temperature": 0.7,
            "max_tokens": 2000,
        }
    )

    status = client.get_runtime_status()
    assert status["ready"] is True
    assert status["mode"] == "mock"


def test_deepseek_status_treats_string_false_mock_as_false() -> None:
    client = DeepSeekClient(
        runtime_config={
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "base_url": "https://api.deepseek.com",
            "api_key": "",
            "mock_llm": "false",
            "temperature": 0.7,
            "max_tokens": 2000,
        }
    )

    status = client.get_runtime_status()
    assert status["ready"] is False
    assert status["mode"] == "real"


def test_deepseek_ensure_ready_rejects_mock_for_real_generation() -> None:
    client = DeepSeekClient(
        runtime_config={
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "base_url": "https://api.deepseek.com",
            "api_key": "",
            "mock_llm": True,
            "temperature": 0.7,
            "max_tokens": 2000,
        }
    )

    with pytest.raises(RuntimeError, match="Mock 演示模式"):
        client.ensure_ready(allow_mock=False)


@pytest.mark.asyncio
async def test_deepseek_generate_rejects_invalid_response_shape(monkeypatch) -> None:
    monkeypatch.setattr("app.services.llm.deepseek_client.httpx.AsyncClient", InvalidShapeAsyncClient)
    client = DeepSeekClient(
        runtime_config={
            "provider": "deepseek",
            "model_name": "deepseek-chat",
            "base_url": "https://api.deepseek.com",
            "api_key": "test-key",
            "mock_llm": False,
            "temperature": 0.7,
            "max_tokens": 2000,
        }
    )
    client.settings = SimpleNamespace(
        deepseek_model="deepseek-chat",
        llm_timeout_seconds=10,
        deepseek_base_url="https://api.deepseek.com",
        deepseek_api_key="test-key",
    )

    with pytest.raises(RuntimeError, match="invalid response shape"):
        await client.generate("sys", "user")
