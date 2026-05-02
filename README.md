# 小说创作 Agent 示例项目

基于 `FastAPI + SQLAlchemy + PostgreSQL + DeepSeek` 的小说创作 Agent 示例项目，提供正式创作链路、Agent 试写链路、WebUI 和 CLI 双入口，适合本地演示、功能验证和后续扩展。

## 项目能力

- 创建小说项目
- 生成小说总纲
- 生成章节规划与正文
- 执行一致性、质量、目标对齐三重验证
- 验证失败后自动重写一次
- 更新章节记忆并落库
- 提供简单版 AI 小说 Agent 主链路
- 支持 WebUI + CLI 双入口

## 项目结构

项目目录按题目要求实现，主链路位于 `app/services/orchestrator/novel_workflow.py`。

## 环境变量

复制 `.env.example` 为 `.env`，并至少配置以下变量：

- `DATABASE_URL`: PostgreSQL 连接串
- `POSTGRES_PASSWORD`: 本地 docker postgres 密码，默认 `postgres`
- `DEEPSEEK_API_KEY`: DeepSeek API Key
- `DEEPSEEK_BASE_URL`: 默认 `https://api.deepseek.com`
- `DEEPSEEK_MODEL`: 默认 `deepseek-chat`
- `QUALITY_THRESHOLD`: 默认 `80`
- `GOAL_THRESHOLD`: 默认 `85`
- `MAX_REWRITE_ATTEMPTS`: 默认 `1`

## 部署与发布说明

- 仓库默认不提交 `.env`、数据库文件、日志、缓存和运行产物
- 本地开发可直接使用 `.env.example` 复制出 `.env`
- `docker-compose.yml` 中的 PostgreSQL 密码通过 `POSTGRES_PASSWORD` 注入，避免把特殊变量写死到仓库
- 若对外发布，建议替换 `.env` 中的真实 API Key，并重新生成一次新的 GitHub PAT 或部署密钥

## 本地启动

```bash
cd novel-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d
python scripts/init_db.py
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 数据库初始化方式

```bash
python scripts/init_db.py
```

## 接口示例

### Agent 试写接口

初始化 Agent 项目：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/agent/projects/init \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "night-patrol-demo",
    "idea": "一个死里逃生的夜巡少年，凭借看见命火残痕的能力，在古城中追查灭门真相。"
  }'
```

生成 Agent 章节：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/agent/chapters/generate \
  -H "Content-Type: application/json" \
  -d '{"project_name": "night-patrol-demo", "chapter_no": 1}'
```

查看 Agent 项目文件：

```bash
curl http://127.0.0.1:8000/api/v1/agent/projects/night-patrol-demo/files
```

重置 Agent 项目生成物：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/agent/projects/night-patrol-demo/reset
```

创建项目：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{
    "title": "九霄夜行录",
    "genre": "东方玄幻",
    "target_audience": "18-35岁男频读者",
    "style_prompt": "节奏快，强冲突，悬念递进",
    "core_selling_points": "升级流、悬疑探案、古代异能"
  }'
```

生成总纲：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/outlines/generate \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1}'
```

生成章节：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chapters/generate \
  -H "Content-Type: application/json" \
  -d '{"project_id": 1, "chapter_no": 1}'
```

查询章节：

```bash
curl http://127.0.0.1:8000/api/v1/chapters/1
```

## 测试

```bash
pytest
```

## 命令行用法

初始化项目：

```bash
python -m app.cli init-project night-patrol-demo "一个死里逃生的夜巡少年，凭借看见命火残痕的能力，在古城中追查灭门真相。"
```

生成章节：

```bash
python -m app.cli generate-chapter night-patrol-demo 1
```

批量生成章节：

```bash
python -m app.cli generate-range night-patrol-demo 1 3 \
  --idea "一个死里逃生的夜巡少年，凭借看见命火残痕的能力，在古城中追查灭门真相。"
```

基于反馈修订章节：

```bash
python -m app.cli revise-chapter night-patrol-demo 1 "强化章末钩子，压缩中段解释段落"
```

开始 5 轮优化：

```bash
python -m app.cli optimize-chapter night-patrol-demo 1 --rounds 5 --feedback "优先提升追读动力和人物压迫感"
```

输出简洁报告并显示实时进度：

```bash
python -m app.cli optimize-chapter night-patrol-demo 1 \
  --rounds 5 \
  --feedback "优先提升追读动力和人物压迫感" \
  --retries 1 \
  --progress \
  --format markdown \
  --report-file reports/chapter-001-optimize.md
```

批量多章五轮优化：

```bash
python -m app.cli optimize-range night-patrol-demo 1 3 \
  --rounds 5 \
  --feedback "统一强化冲突密度和章末钩子" \
  --concurrency 2 \
  --retries 1 \
  --progress \
  --format report \
  --report-file reports/range-001-003.txt
```

中断后继续优化：

```bash
python -m app.cli resume-run night-patrol-demo optimize_20260427_210000_000001 \
  --concurrency 2 \
  --retries 1 \
  --progress \
  --format markdown \
  --report-file reports/resume-run.md
```

查看章节详情：

```bash
python -m app.cli chapter-details night-patrol-demo 1
```

查看项目文件：

```bash
python -m app.cli list-files night-patrol-demo
```

查看批量运行记录：

```bash
python -m app.cli list-runs night-patrol-demo
python -m app.cli get-run night-patrol-demo run_20260427_125419_915018
```

重置项目：

```bash
python -m app.cli reset-project night-patrol-demo
```

## 已知待优化项

- 目前未接入 Alembic，数据库初始化使用 `create_all`
- Prompt 与输出结构已可扩展，但尚未做版本管理
- 记忆系统为结构化摘要版，尚未加入检索和冲突检测
- 当前 Validator/Writer 对 JSON 的兜底较轻量，后续可增强 schema 校验
- API 暂未引入认证、限流、任务队列
