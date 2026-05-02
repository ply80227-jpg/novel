from sqlalchemy import desc, select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models.llm_profile import LLMProfile


class LLMProfileRepository:
    IDENTITY_FIELDS = ("provider", "base_url", "model_name")

    def __init__(self, db: Session):
        self.db = db

    def ensure_default(self) -> LLMProfile:
        active = self.get_active()
        if active:
            return active

        existing = self.db.execute(select(LLMProfile).order_by(desc(LLMProfile.id))).scalars().first()
        if existing:
            self.activate(existing.id)
            return self.get_active()

        settings = get_settings()
        profile = LLMProfile(
            name="Default DeepSeek",
            provider="deepseek",
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
            model_name=settings.deepseek_model,
            temperature="0.7",
            max_tokens=3000,
            mock_llm=settings.mock_llm,
            is_active=True,
        )
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def list(self) -> list[LLMProfile]:
        self.ensure_default()
        stmt = select(LLMProfile).order_by(desc(LLMProfile.is_active), desc(LLMProfile.id))
        return list(self.db.execute(stmt).scalars().all())

    def get(self, profile_id: int) -> LLMProfile | None:
        return self.db.get(LLMProfile, profile_id)

    def get_active(self) -> LLMProfile | None:
        stmt = select(LLMProfile).where(LLMProfile.is_active.is_(True))
        return self.db.execute(stmt).scalars().first()

    def create(self, **kwargs) -> LLMProfile:
        if kwargs.get("is_active"):
            self.db.execute(update(LLMProfile).values(is_active=False))
        profile = LLMProfile(**kwargs)
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def update(self, profile_id: int, **kwargs) -> LLMProfile | None:
        profile = self.get(profile_id)
        if not profile:
            return None
        changed_identity = [
            field
            for field in self.IDENTITY_FIELDS
            if field in kwargs and str(kwargs[field]).strip() != str(getattr(profile, field)).strip()
        ]
        if changed_identity:
            raise ValueError("Model identity changes require creating a new LLM profile")
        if kwargs.get("is_active"):
            self.db.execute(update(LLMProfile).values(is_active=False))
        for key, value in kwargs.items():
            setattr(profile, key, value)
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def activate(self, profile_id: int) -> LLMProfile | None:
        profile = self.get(profile_id)
        if not profile:
            return None
        self.db.execute(update(LLMProfile).values(is_active=False))
        profile.is_active = True
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def delete(self, profile_id: int) -> bool:
        profile = self.get(profile_id)
        if not profile:
            return False
        was_active = profile.is_active
        self.db.delete(profile)
        if was_active:
            self.db.flush()
            replacement = self.db.execute(select(LLMProfile).order_by(desc(LLMProfile.id))).scalars().first()
            if replacement:
                replacement.is_active = True
                self.db.add(replacement)
        self.db.commit()
        return True
