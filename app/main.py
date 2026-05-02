from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1 import agent, chapters, delivery, health, knowledge, outlines, projects, settings as model_settings, tts
from app.core.config import get_settings
from app.webui import router as webui_router

settings = get_settings()
WEB_ASSETS_DIR = Path(__file__).resolve().parents[1] / "web" / "assets"
app = FastAPI(title=settings.app_name)
app.mount("/assets", StaticFiles(directory=WEB_ASSETS_DIR), name="assets")
app.include_router(webui_router)
app.include_router(health.router, prefix="/api/v1")
app.include_router(projects.router, prefix="/api/v1")
app.include_router(delivery.router, prefix="/api/v1")
app.include_router(agent.router, prefix="/api/v1")
app.include_router(outlines.router, prefix="/api/v1")
app.include_router(chapters.router, prefix="/api/v1")
app.include_router(model_settings.router, prefix="/api/v1")
app.include_router(knowledge.router, prefix="/api/v1")
app.include_router(tts.router, prefix="/api/v1")
