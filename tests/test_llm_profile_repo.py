from app.repositories.llm_profile_repo import LLMProfileRepository
from app.schemas.llm_profile import LLMProfileCreate
from app.services.llm.deepseek_client import DeepSeekClient


def test_update_active_profile_keeps_it_active(db_session) -> None:
    repo = LLMProfileRepository(db_session)
    profile = repo.create(
        name="Configured",
        provider="deepseek",
        api_key="real-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-chat",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )

    updated = repo.update(profile.id, temperature="0.8", is_active=True)

    assert updated.is_active is True
    assert updated.model_name == "deepseek-chat"
    assert updated.temperature == "0.8"
    assert repo.get_active().id == profile.id


def test_update_profile_rejects_model_identity_change(db_session) -> None:
    repo = LLMProfileRepository(db_session)
    profile = repo.create(
        name="Configured",
        provider="deepseek",
        api_key="real-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-chat",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )

    try:
        repo.update(profile.id, model_name="deepseek-reasoner", is_active=True)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected model identity update to be rejected")

    assert repo.get(profile.id).model_name == "deepseek-chat"


def test_create_active_profile_deactivates_previous(db_session) -> None:
    repo = LLMProfileRepository(db_session)
    first = repo.create(
        name="First",
        provider="deepseek",
        api_key="first-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-chat",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )
    second = repo.create(
        name="Second",
        provider="deepseek",
        api_key="second-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-reasoner",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )

    db_session.refresh(first)
    assert first.is_active is False
    assert second.is_active is True
    assert repo.get_active().id == second.id


def test_delete_active_profile_activates_latest_remaining(db_session) -> None:
    repo = LLMProfileRepository(db_session)
    first = repo.create(
        name="First",
        provider="deepseek",
        api_key="first-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-chat",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )
    second = repo.create(
        name="Second",
        provider="deepseek",
        api_key="second-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-reasoner",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )

    assert repo.delete(second.id) is True

    db_session.refresh(first)
    assert first.is_active is True
    assert repo.get_active().id == first.id


def test_delete_active_profile_commits_once(db_session, monkeypatch) -> None:
    repo = LLMProfileRepository(db_session)
    first = repo.create(
        name="First",
        provider="deepseek",
        api_key="first-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-chat",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )
    second = repo.create(
        name="Second",
        provider="deepseek",
        api_key="second-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-reasoner",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )
    commits = 0
    original_commit = db_session.commit

    def counted_commit():
        nonlocal commits
        commits += 1
        original_commit()

    monkeypatch.setattr(db_session, "commit", counted_commit)

    assert repo.delete(second.id) is True

    db_session.refresh(first)
    assert commits == 1
    assert first.is_active is True


def test_runtime_status_uses_active_profile_from_session(db_session) -> None:
    repo = LLMProfileRepository(db_session)
    profile = repo.create(
        name="Ready Profile",
        provider="deepseek",
        api_key="sk-real-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-v4-flash",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )

    status = DeepSeekClient().get_runtime_status(db_session)

    assert status["ready"] is True
    assert status["profile_id"] == profile.id
    assert status["profile_name"] == "Ready Profile"
    assert status["model_name"] == "deepseek-v4-flash"
    assert status["has_api_key"] is True


def test_same_provider_different_models_are_distinct_profiles(db_session) -> None:
    repo = LLMProfileRepository(db_session)
    chat = repo.create(
        name="DeepSeek Chat",
        provider="deepseek",
        api_key="chat-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-chat",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )
    reasoner = repo.create(
        name="DeepSeek Reasoner",
        provider="deepseek",
        api_key="reasoner-key",
        base_url="https://api.deepseek.com",
        model_name="deepseek-reasoner",
        temperature="0.7",
        max_tokens=3000,
        mock_llm=False,
        is_active=True,
    )

    assert chat.id != reasoner.id
    assert repo.get(chat.id).model_name == "deepseek-chat"
    assert repo.get(reasoner.id).model_name == "deepseek-reasoner"


def test_llm_profile_schema_cleans_polluted_text_fields() -> None:
    payload = LLMProfileCreate(
        name="\ufeff DeepSeek Chat\u200b ",
        provider="deepseek\u200b",
        api_key="key",
        base_url=" https://api.deepseek.com\u200b ",
        model_name=" deepseek-chat\u200d ",
    )

    assert payload.name == "DeepSeek Chat"
    assert payload.provider == "deepseek"
    assert payload.base_url == "https://api.deepseek.com"
    assert payload.model_name == "deepseek-chat"


def test_llm_profile_schema_rejects_invalid_provider() -> None:
    try:
        LLMProfileCreate(
            name="Bad Provider",
            provider="ddeepseek",
            api_key="key",
            base_url="https://api.deepseek.com",
            model_name="deepseek-chat",
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected invalid provider to be rejected")
