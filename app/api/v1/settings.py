from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.repositories.llm_profile_repo import LLMProfileRepository
from app.schemas.llm_profile import LLMProfileCreate, LLMProfileRead, LLMProfileTestRequest, LLMProfileTestResult, LLMProfileUpdate, LLMRoleBindingUpdate
from app.services.llm.deepseek_client import DeepSeekClient

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/llm-profiles", response_model=list[LLMProfileRead])
def list_llm_profiles(db: Session = Depends(get_db_session)):
    repo = LLMProfileRepository(db)
    return [LLMProfileRead.from_model(profile) for profile in repo.list()]


@router.post("/llm-profiles", response_model=LLMProfileRead)
def create_llm_profile(payload: LLMProfileCreate, db: Session = Depends(get_db_session)):
    data = payload.model_dump()
    source_profile_id = data.pop("source_profile_id", None)
    if source_profile_id and not data.get("api_key"):
        source = LLMProfileRepository(db).get(source_profile_id)
        if not source:
            raise HTTPException(status_code=404, detail="Source LLM profile not found")
        data["api_key"] = source.api_key
    data["is_active"] = True
    profile = LLMProfileRepository(db).create(**data)
    return LLMProfileRead.from_model(profile)


@router.get("/llm-profiles/active", response_model=LLMProfileRead)
def get_active_llm_profile(db: Session = Depends(get_db_session)):
    repo = LLMProfileRepository(db)
    profile = repo.ensure_default()
    return LLMProfileRead.from_model(profile)


@router.get("/llm-status")
def get_llm_status(db: Session = Depends(get_db_session)):
    return DeepSeekClient().get_runtime_status(db)


@router.get("/llm-role-bindings")
def get_llm_role_bindings(db: Session = Depends(get_db_session)):
    client = DeepSeekClient()
    bindings = client.load_role_bindings()
    return {
        "bindings": bindings,
        "roles": [client.get_runtime_status(db, role=role) for role in client.ROLE_LABELS],
    }


@router.put("/llm-role-bindings")
def update_llm_role_bindings(payload: LLMRoleBindingUpdate, db: Session = Depends(get_db_session)):
    repo = LLMProfileRepository(db)
    data = payload.model_dump()
    for role, profile_id in data.items():
        if profile_id and not repo.get(profile_id):
            raise HTTPException(status_code=404, detail=f"LLM profile not found for role {role}")
    client = DeepSeekClient()
    bindings = client.save_role_bindings(data)
    return {
        "bindings": bindings,
        "roles": [client.get_runtime_status(db, role=role) for role in client.ROLE_LABELS],
    }


@router.get("/llm-profiles/{profile_id}", response_model=LLMProfileRead)
def get_llm_profile(profile_id: int, db: Session = Depends(get_db_session)):
    profile = LLMProfileRepository(db).get(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="LLM profile not found")
    return LLMProfileRead.from_model(profile)


@router.put("/llm-profiles/{profile_id}", response_model=LLMProfileRead)
def update_llm_profile(profile_id: int, payload: LLMProfileUpdate, db: Session = Depends(get_db_session)):
    repo = LLMProfileRepository(db)
    current = repo.get(profile_id)
    if not current:
        raise HTTPException(status_code=404, detail="LLM profile not found")
    data = payload.model_dump(exclude_none=True)
    if data.get("api_key") is None:
        data.pop("api_key", None)
    data["is_active"] = True
    try:
        profile = repo.update(profile_id, **data)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail="模型供应商、Base URL 或模型名称变化时请创建新的模型配置，不能覆盖已有配置 ID。") from exc
    return LLMProfileRead.from_model(profile)


@router.post("/llm-profiles/{profile_id}/activate", response_model=LLMProfileRead)
def activate_llm_profile(profile_id: int, db: Session = Depends(get_db_session)):
    profile = LLMProfileRepository(db).activate(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="LLM profile not found")
    return LLMProfileRead.from_model(profile)


@router.delete("/llm-profiles/{profile_id}")
def delete_llm_profile(profile_id: int, db: Session = Depends(get_db_session)):
    repo = LLMProfileRepository(db)
    profile = repo.get(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="LLM profile not found")
    repo.delete(profile_id)
    DeepSeekClient().remove_role_bindings_for_profile(profile_id)
    return {"deleted": True, "profile_id": profile_id}


@router.post("/llm-profiles/test", response_model=LLMProfileTestResult)
async def test_llm_profile(payload: LLMProfileTestRequest):
    client = DeepSeekClient()
    runtime = {
        "provider": payload.provider,
        "api_key": payload.api_key,
        "base_url": payload.base_url,
        "model_name": payload.model_name,
        "temperature": float(payload.temperature),
        "max_tokens": int(payload.max_tokens),
        "mock_llm": payload.mock_llm,
    }
    try:
        result = await client.test_connection(runtime)
        return LLMProfileTestResult(**result)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
