from app.core.config import get_settings
from app.core.logger import get_logger
from app.services.validator.consistency_validator import ConsistencyValidator
from app.services.validator.goal_validator import GoalValidator
from app.services.validator.quality_validator import QualityValidator


class ValidatorService:
    def __init__(
        self,
        consistency_validator: ConsistencyValidator,
        quality_validator: QualityValidator,
        goal_validator: GoalValidator,
    ):
        self.consistency_validator = consistency_validator
        self.quality_validator = quality_validator
        self.goal_validator = goal_validator
        self.settings = get_settings()
        self.logger = get_logger(self.__class__.__name__)

    async def validate(self, payload: dict) -> dict:
        consistency = await self.consistency_validator.validate(payload)
        quality = await self.quality_validator.validate(payload)
        goal = await self.goal_validator.validate(payload)
        passed = (
            consistency["pass"]
            and quality["score"] >= self.settings.quality_threshold
            and goal["score"] >= self.settings.goal_threshold
        )
        self.logger.info("Validation complete: %s", passed)
        return {
            "passed": passed,
            "consistency": consistency,
            "quality": quality,
            "goal": goal,
        }
