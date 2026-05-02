import json
import re
from pathlib import Path
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logger import get_logger
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.repositories.llm_profile_repo import LLMProfileRepository
from app.schemas.llm import LLMGenerateResponse
from app.services.llm.base import BaseLLMClient
from app.utils.json_utils import coerce_bool


class DeepSeekClient(BaseLLMClient):
    ROLE_LABELS = {
        "outline": "总纲 Agent",
        "writer": "写作/重构 Agent",
        "reviewer": "审查 Agent",
    }

    def __init__(self, runtime_config: dict[str, Any] | None = None) -> None:
        self.settings = get_settings()
        self.logger = get_logger(self.__class__.__name__)
        self.runtime_config = runtime_config

    def _base_runtime_config(self) -> dict[str, Any]:
        return {
            "provider": "deepseek",
            "model_name": self.settings.deepseek_model,
            "base_url": self.settings.deepseek_base_url,
            "api_key": self.settings.deepseek_api_key,
            "mock_llm": getattr(self.settings, "mock_llm", False),
            "temperature": 0.7,
            "max_tokens": 2000,
            "profile_id": None,
            "profile_name": "Environment",
        }

    def _config_from_profile(self, db: Session) -> dict[str, Any]:
        config = self._base_runtime_config()
        record = LLMProfileRepository(db).ensure_default()
        config.update(self._runtime_from_profile(record))
        return config

    def _runtime_from_profile(self, record) -> dict[str, Any]:
        return {
            "provider": record.provider,
            "model_name": record.model_name,
            "base_url": record.base_url,
            "api_key": record.api_key,
            "mock_llm": record.mock_llm,
            "temperature": float(record.temperature),
            "max_tokens": int(record.max_tokens),
            "profile_id": record.id,
            "profile_name": record.name,
        }

    def _role_binding_path(self) -> Path:
        return Path(self.settings.projects_root).resolve() / "llm_role_profiles.json"

    def load_role_bindings(self) -> dict[str, int]:
        path = self._role_binding_path()
        if not path.exists():
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        bindings = {}
        for role, profile_id in data.items():
            if role not in self.ROLE_LABELS or not profile_id:
                continue
            try:
                bindings[role] = int(profile_id)
            except (TypeError, ValueError):
                continue
        return bindings

    def save_role_bindings(self, bindings: dict[str, int | None]) -> dict[str, int]:
        current = self.load_role_bindings()
        for role, profile_id in bindings.items():
            if role not in self.ROLE_LABELS:
                continue
            if profile_id:
                current[role] = int(profile_id)
            else:
                current.pop(role, None)
        path = self._role_binding_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
        return current

    def remove_role_bindings_for_profile(self, profile_id: int) -> dict[str, int]:
        current = self.load_role_bindings()
        filtered = {role: bound_id for role, bound_id in current.items() if bound_id != profile_id}
        if filtered != current:
            path = self._role_binding_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(filtered, ensure_ascii=False, indent=2), encoding="utf-8")
        return filtered

    def _config_from_role(self, db: Session, role: str | None) -> dict[str, Any]:
        config = self._base_runtime_config()
        repo = LLMProfileRepository(db)
        record = None
        if role:
            profile_id = self.load_role_bindings().get(role)
            if profile_id:
                record = repo.get(profile_id)
        record = record or repo.ensure_default()
        config.update(
            self._runtime_from_profile(record)
        )
        config["role"] = role
        config["role_label"] = self.ROLE_LABELS.get(role or "", "默认 Agent")
        return config

    def resolve_runtime_config(self, db: Session | None = None, role: str | None = None) -> dict[str, Any]:
        if self.runtime_config is not None:
            return dict(self.runtime_config)
        if db is not None:
            return self._config_from_role(db, role)

        config = {
            "provider": "deepseek",
            "model_name": self.settings.deepseek_model,
            "base_url": self.settings.deepseek_base_url,
            "api_key": self.settings.deepseek_api_key,
            "mock_llm": getattr(self.settings, "mock_llm", False),
            "temperature": 0.7,
                "max_tokens": 2000,
            }
        db = SessionLocal()
        try:
            config = self._config_from_role(db, role)
        except Exception as exc:
            self.logger.warning("LLM profile override unavailable: %s", exc)
        finally:
            db.close()
        return config

    def get_runtime_status(self, db: Session | None = None, role: str | None = None) -> dict[str, Any]:
        try:
            runtime = self.resolve_runtime_config(db, role)
        except Exception as exc:
            return {
                "ready": False,
                "mode": "real",
                "reason": f"模型配置读取失败：{exc}",
                "provider": None,
                "model_name": None,
                "base_url": None,
                "mock_llm": False,
                "has_api_key": False,
                "profile_id": None,
                "profile_name": None,
                "role": role,
                "role_label": self.ROLE_LABELS.get(role or "", "默认 Agent"),
            }
        mock_llm = coerce_bool(runtime.get("mock_llm"))
        has_api_key = self._has_real_api_key(str(runtime.get("api_key", "")))
        ready = mock_llm or (has_api_key and bool(runtime.get("base_url")) and bool(runtime.get("model_name")))
        reason = "Mock LLM enabled."
        if not mock_llm:
            if not has_api_key:
                reason = "API Key 未配置。请先填写真实 API Key，或明确启用 Mock 模式。"
            elif not runtime.get("base_url"):
                reason = "Base URL 未配置。"
            elif not runtime.get("model_name"):
                reason = "模型名称未配置。"
            else:
                reason = "模型配置可用于生成。"
        return {
            "ready": ready,
            "mode": "mock" if mock_llm else "real",
            "reason": reason,
            "provider": runtime.get("provider"),
            "model_name": runtime.get("model_name"),
            "base_url": runtime.get("base_url"),
            "mock_llm": mock_llm,
            "has_api_key": has_api_key,
            "profile_id": runtime.get("profile_id"),
            "profile_name": runtime.get("profile_name"),
            "role": runtime.get("role"),
            "role_label": runtime.get("role_label"),
        }

    def ensure_ready(self, db: Session | None = None, role: str | None = None, allow_mock: bool = True) -> dict[str, Any]:
        status = self.get_runtime_status(db, role)
        if not status["ready"]:
            raise RuntimeError(f"模型未配置：{status['reason']}")
        if status.get("mock_llm") and not allow_mock:
            raise RuntimeError("当前模型处于 Mock 演示模式，不能执行真实生成。请在设置中关闭 Mock 并配置真实 API Key。")
        return status

    async def test_connection(self, runtime: dict[str, Any]) -> dict[str, Any]:
        if coerce_bool(runtime.get("mock_llm")):
            return {
                "ok": True,
                "provider": runtime["provider"],
                "model_name": runtime["model_name"],
                "base_url": runtime["base_url"],
                "message": "Mock LLM enabled, connection treated as healthy.",
            }
        if not self._has_real_api_key(str(runtime.get("api_key", ""))):
            raise RuntimeError("API Key 未配置。请先填写真实 API Key，或明确启用 Mock 模式。")

        payload = {
            "model": runtime["model_name"],
            "messages": [{"role": "user", "content": "ping"}],
            "temperature": float(runtime.get("temperature", 0.1)),
            "max_tokens": 8,
        }
        try:
            async with httpx.AsyncClient(timeout=min(self.settings.llm_timeout_seconds, 20)) as client:
                response = await client.post(
                    f"{runtime['base_url'].rstrip('/')}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {runtime['api_key']}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(f"{runtime['provider']} API error: {exc.response.status_code} {exc.response.text}") from exc
        except httpx.HTTPError as exc:
            raise RuntimeError(f"{runtime['provider']} request failed: {type(exc).__name__}: {exc}") from exc

        return {
            "ok": True,
            "provider": runtime["provider"],
            "model_name": runtime["model_name"],
            "base_url": runtime["base_url"],
            "message": "Connection successful.",
        }

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_format: dict[str, Any] | None = None,
    ) -> LLMGenerateResponse:
        runtime = self.resolve_runtime_config()
        if coerce_bool(runtime.get("mock_llm")):
            return self._mock_generate(system_prompt=system_prompt, user_prompt=user_prompt)
        if not self._has_real_api_key(str(runtime.get("api_key", ""))):
            raise RuntimeError("模型未配置：API Key 未配置。请先填写真实 API Key，或明确启用 Mock 模式。")
        effective_temperature = float(runtime.get("temperature", temperature))
        effective_max_tokens = int(runtime.get("max_tokens", max_tokens))

        payload: dict[str, Any] = {
            "model": runtime["model_name"],
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": effective_temperature,
            "max_tokens": effective_max_tokens,
        }
        if response_format:
            payload["response_format"] = response_format

        self.logger.info("LLM call start")
        try:
            async with httpx.AsyncClient(timeout=self.settings.llm_timeout_seconds) as client:
                response = await client.post(
                    f"{runtime['base_url'].rstrip('/')}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {runtime['api_key']}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            self.logger.exception("LLM call http error")
            raise RuntimeError(f"{runtime['provider']} API error: {exc.response.status_code} {exc.response.text}") from exc
        except httpx.HTTPError as exc:
            self.logger.exception("LLM call failed")
            raise RuntimeError(f"{runtime['provider']} request failed: {type(exc).__name__}: {exc}") from exc

        raw_response = response.json()
        self.logger.info("LLM call end")
        try:
            content = raw_response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"{runtime['provider']} API returned an invalid response shape") from exc
        return LLMGenerateResponse(content=content, raw_response=raw_response)

    def _mock_generate(self, system_prompt: str, user_prompt: str) -> LLMGenerateResponse:
        chapter_no = 1
        chapter_match = re.search(r"第\s*(\d+)\s*章", user_prompt)
        if chapter_match:
            chapter_no = int(chapter_match.group(1))
        else:
            chapter_plan_match = re.search(r"章纲：.*?['\"]chapter_no['\"]\s*:\s*(\d+)", user_prompt, re.S)
            if chapter_plan_match:
                chapter_no = int(chapter_plan_match.group(1))
            else:
                chapter_json_matches = re.findall(r"['\"]chapter_no['\"]\s*:\s*(\d+)", user_prompt)
                if chapter_json_matches:
                    chapter_no = int(chapter_json_matches[-1])

        if "生成小说总纲" in user_prompt:
            content = (
                '{"story_hook":"少年在尸山血海中醒来，发现自己能看见命火残痕。",'
                '"worldview":{"rules":["命火决定修行潜力","古城夜禁后妖祟横行"]},'
                '"protagonist":{"name":"陆沉","traits":["冷静","执拗"]},'
                '"supporting_roles":[{"name":"苏青禾","role":"搭档"}],'
                '"main_conflict":"主角必须破解灭门真相并在王朝追杀下活下去",'
                '"chapter_outlines":[{"chapter_no":1,"title":"血夜苏醒"},{"chapter_no":2,"title":"命火初现"},{"chapter_no":3,"title":"古城追索"},{"chapter_no":4,"title":"夜禁异变"},{"chapter_no":5,"title":"疑案重重"},{"chapter_no":6,"title":"黑市探针"},{"chapter_no":7,"title":"第一次反杀"},{"chapter_no":8,"title":"命火晋阶"},{"chapter_no":9,"title":"幕后线索"},{"chapter_no":10,"title":"城外死局"}]}'
            )
        elif "生成第" in user_prompt and "章章纲" in user_prompt:
            plans = {
                1: '{"chapter_no":1,"title":"血夜苏醒","goal":"建立悬念并抛出主线谜团","conflict":"主角醒来后被巡夜司追捕","key_beats":["尸堆醒来","发现命火","逃离追捕"],"ending_hook":"主角在废墟中看到熟悉的灭门纹章","scenes":[{"name":"尸山苏醒","purpose":"开场抓人"},{"name":"街巷追逃","purpose":"制造冲突"}]}',
                2: '{"chapter_no":2,"title":"命火初现","goal":"展示主角能力并引出搭档","conflict":"主角需要隐藏异能并甩开第二轮搜捕","key_beats":["研究命火残痕","遭遇苏青禾","临场脱险"],"ending_hook":"苏青禾看穿主角身上的异常","scenes":[{"name":"废坊验痕","purpose":"解释能力"},{"name":"雨巷相遇","purpose":"引入配角"}]}',
                3: '{"chapter_no":3,"title":"古城追索","goal":"让主角正式踏上调查","conflict":"主角找到线索同时被黑手盯上","key_beats":["潜入黑市","交换情报","第一次反侦查"],"ending_hook":"线索指向巡夜司内部","scenes":[{"name":"黑市问价","purpose":"推进调查"},{"name":"暗巷尾随","purpose":"增加危机"}]}'
            }
            content = plans.get(chapter_no, '{"chapter_no":%d,"title":"第%d章推进","goal":"推进主线","conflict":"新危机出现","key_beats":["承接上章","制造冲突","留下悬念"],"ending_hook":"新的敌人出现","scenes":[{"name":"主线推进","purpose":"延续节奏"}]}' % (chapter_no, chapter_no))
        elif "写作章节" in user_prompt:
            chapters = {
                1: '{"title":"血夜苏醒","summary":"陆沉于尸山中苏醒，觉醒命火感知，在巡夜司追捕下逃出生天，并发现灭门线索。","content":"夜雨像刀子一样落下。陆沉从尸堆里睁开眼时，鼻腔里全是血腥与泥水的味道。\\n\\n他本该死在三日前的灭门夜里，可胸口那一点灼热命火却顽强地跳动着，让他在冰冷尸山间重新爬起。远处巡夜司的火把逼近，甲叶碰撞声像催命的钟。\\n\\n陆沉踉跄着翻下乱石坡，忽然看见每一具尸体上都残留着淡红色火痕，那些火痕汇成一条细线，直指城西废坊。这个发现让他心头发冷，也让他第一次意识到，自己能看见别人看不见的命火残痕。\\n\\n追兵很快封住巷口。陆沉借着暴雨和熟悉地形钻进废弃水渠，在最窄的石缝里屏住呼吸，听着铁靴从头顶碾过。等到脚步远去，他才一点点爬出来，浑身像从冰窟里捞起。\\n\\n城西废坊里，一枚被烧得发黑的铜纹章静静嵌在断墙间。陆沉伸手擦去灰烬，瞳孔骤缩。那是三日前出现在他家门前的纹章。真正的猎杀，今晚才刚开始。"}',
                2: '{"title":"命火初现","summary":"陆沉在废坊中验证命火残痕能力，遇见苏青禾，并在第二轮追捕中险险脱身。","content":"破晓前的废坊像一头伏在黑暗里的巨兽。陆沉握着那枚烧黑的铜纹章，指尖仍能感到命火残痕缓慢跳动。\\n\\n他尝试将心神沉入那抹微热，墙角、砖缝、碎木上的残痕竟一一亮起，像有人在夜色里替他重演三日前的杀戮轨迹。凶手不是一人，而是训练有素的三人小队。这个发现让陆沉背脊发寒。\\n\\n巷外忽然传来轻响。一个披着青色短斗篷的少女翻墙落下，动作轻得像猫。她盯着陆沉手中的纹章，眼神凌厉得不像路人。\\n\\n“你若再站着不动，巡夜司下一刻就会封死这里。”少女压低声音，先一步掀开地砖，露出通往旧排水渠的暗口。她自称苏青禾，说自己也在查这枚纹章背后的人。\\n\\n两人来不及试探，外头已经响起整齐急促的脚步声。陆沉借着命火残痕判断追兵方位，带着苏青禾在交错水道中三次改道，险而又险地甩开包围。\\n\\n出口前，苏青禾忽然回头看他，目光落在他瞳孔深处尚未散尽的红痕上。她轻声道：‘你身上的命火，不像活人该有的样子。’"}',
                3: '{"title":"古城追索","summary":"陆沉与苏青禾深入黑市追查纹章来源，却发现巡夜司内部也有人牵涉其中。","content":"天色彻底亮起时，古城的黑市才真正睁开眼。陆沉压低斗笠，跟着苏青禾穿过潮湿狭窄的青石巷。\\n\\n命火残痕在这里比任何地方都要杂乱，赌坊、药铺、兵器摊，到处都残留着欲望与杀意灼出的微光。陆沉第一次意识到，这座城也许从来没有真正干净过。\\n\\n苏青禾带他去见一名专门倒卖旧案情报的老人。老人见到铜纹章后脸色微变，只肯说这东西近年只在巡夜司秘库流转过。话音未落，门外便响起木板断裂的脆响。\\n\\n两人翻窗而出，刚落进后巷，就看见一队便装刀手正分散堵截。陆沉借命火残痕提前看穿埋伏路线，反拉着苏青禾钻入香烛铺后门，在烟雾与火气间甩脱尾随。\\n\\n可就在他们暂得喘息时，苏青禾从怀里掏出一张刚偷出的秘库签条。上面盖着巡夜司内署的火漆印。陆沉盯着那枚印记，心一点点沉了下去。凶手，也许一直就在城里最亮的地方。"}'
            }
            content = chapters.get(chapter_no, '{"title":"第%d章推进","summary":"主角继续推进调查并遭遇新危机。","content":"新的一章开始，陆沉沿着旧线索继续追查真相，却在临近答案时遭遇更强的阻力。真正的风暴正在逼近。"}' % chapter_no)
        elif "PlannerAgent" in system_prompt:
            content = '{"story_bible":"# Story Bible\n\n- 核心设定：命火与古城夜巡。\n- 主线冲突：主角在追查灭门案时卷入王朝阴谋。","outline":"# Outline\n\n## 前10章\n1. 血夜苏醒\n2. 命火初现\n3. 古城追索\n4. 夜禁异变\n5. 疑案重重\n6. 黑市探针\n7. 第一次反杀\n8. 命火晋阶\n9. 幕后线索\n10. 城外死局","characters":"# Characters\n\n- 陆沉：冷静执拗，能看见命火残痕。\n- 苏青禾：聪明果断，主角搭档。","style_guide":"# Style Guide\n\n- 节奏快\n- 冲突前置\n- 章节结尾必须留钩子\n- 爽点与悬疑并行"}'
        elif "WriterAgent" in system_prompt and "初稿" in system_prompt:
            content = json.dumps(
                {
                    "chapter_markdown": f"# 第{chapter_no}章 血夜苏醒\n\n【初稿】\n\n夜雨像刀子一样落下。陆沉在尸山间苏醒，胸口命火灼痛，巡夜司火把已逼近巷口。\n\n他第一次看见命火残痕，也第一次意识到自己可能没死透。\n\n当他在废坊墙缝里摸到那枚熟悉的铜纹章时，真正的猎杀才刚开始。"
                },
                ensure_ascii=False,
            )
        elif "WriterAgent" in system_prompt and "修订章节" in system_prompt:
            content = json.dumps(
                {
                    "chapter_markdown": f"# 第{chapter_no}章 血夜苏醒\n\n夜雨像刀子一样落下。陆沉从尸山间踉跄起身，胸口命火灼烧，巡夜司的火把已封住长街。\n\n他顺着尸体上残留的命火痕迹逃入废坊，在风雨与血腥中第一次确认，自己能看见别人看不见的线索。\n\n可当他从断墙里抠出那枚熟悉的铜纹章时，陆沉终于明白，灭门夜根本没有结束。"
                },
                ensure_ascii=False,
            )
        elif "ReviewerAgent" in system_prompt:
            if "【初稿】" in user_prompt:
                content = '{"pass": false, "score": 78, "issues": [{"type": "hook", "severity": "medium", "message": "结尾钩子还不够强"}, {"type": "flow", "severity": "low", "message": "初稿痕迹明显，语言可再打磨"}], "suggestions": ["强化结尾悬念", "去掉初稿提示并润色句子"], "dimensions": {"plot_consistency": 80, "character_consistency": 84, "pace": 72, "highlight_moments": 79, "ending_hook": 68, "prose": 78}, "revision_focus": ["增强章节结尾悬念", "删除初稿说明并润色句子"]}'
            else:
                content = '{"pass": true, "score": 88, "issues": [], "suggestions": [], "dimensions": {"plot_consistency": 88, "character_consistency": 87, "pace": 85, "highlight_moments": 86, "ending_hook": 90, "prose": 89}, "revision_focus": []}'
        elif "一致性审校员" in system_prompt:
            content = '{"pass": true, "issues": []}'
        elif "质量编辑" in system_prompt:
            content = '{"score": 86, "issues": []}'
        elif "目标对齐评审员" in system_prompt:
            content = '{"score": 90, "issues": []}'
        elif "记忆整理器" in system_prompt:
            content = '{"summary":"陆沉死里逃生并发现灭门纹章线索","character_updates":["陆沉觉醒命火残痕感知"],"foreshadowing":["神秘纹章可能关联幕后黑手"],"timeline_events":["灭门夜后三日苏醒","当夜逃离巡夜司追捕"]}'
        elif "修订编辑" in system_prompt:
            content = '{"title":"血夜苏醒","summary":"修订后章节摘要","content":"修订后正文内容"}'
        else:
            content = '{"ok": true}'

        return LLMGenerateResponse(content=content, raw_response={"mock": True})

    def _has_real_api_key(self, value: str) -> bool:
        normalized = value.strip()
        return bool(normalized) and normalized.lower() not in {"your_api_key", "your-api-key", "change_me", "changeme"}
