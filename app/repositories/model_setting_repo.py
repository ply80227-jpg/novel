from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models.model_setting import ModelSetting


class ModelSettingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_current(self) -> ModelSetting:
        setting = self.db.execute(select(ModelSetting).where(ModelSetting.id == 1)).scalars().first()
        if setting:
            return setting

        app_settings = get_settings()
        setting = ModelSetting(
            id=1,
            provider="deepseek",
            model_name=app_settings.deepseek_model,
            base_url=app_settings.deepseek_base_url,
            temperature="0.7",
            max_tokens=3000,
            mock_llm=app_settings.mock_llm,
        )
        self.db.add(setting)
        self.db.commit()
        self.db.refresh(setting)
        return setting

    def update_current(self, **kwargs) -> ModelSetting:
        setting = self.get_current()
        for key, value in kwargs.items():
            setattr(setting, key, value)
        self.db.add(setting)
        self.db.commit()
        self.db.refresh(setting)
        return setting
