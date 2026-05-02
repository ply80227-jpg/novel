from app.services.llm.base import BaseLLMClient
from app.services.llm.prompt_loader import PromptLoader
from app.utils.json_utils import coerce_bool, coerce_list, parse_json_maybe


class ConsistencyValidator:
    def __init__(self, llm_client: BaseLLMClient, prompt_loader: PromptLoader):
        self.llm_client = llm_client
        self.prompt_loader = prompt_loader

    async def validate(self, payload: dict) -> dict:
        system_prompt = self.prompt_loader.load("validator", "consistency.system.txt")
        template = self.prompt_loader.load("validator", "consistency.user.txt")
        response = await self.llm_client.generate(
            system_prompt=system_prompt,
            user_prompt=template.format(payload=payload),
            temperature=0.2,
            max_tokens=1200,
            response_format={"type": "json_object"},
        )
        data = parse_json_maybe(response.content, default={})
        return {"pass": coerce_bool(data.get("pass")), "issues": coerce_list(data.get("issues"))}
