from fastapi import FastAPI

from app.config import get_settings
from app.routes.jobs import router as jobs_router

settings = get_settings()
app = FastAPI(title=settings.app_name)
app.include_router(jobs_router)
