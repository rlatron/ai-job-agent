from functools import lru_cache
from os import getenv
from pathlib import Path

from pydantic import BaseModel, Field
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


class Settings(BaseModel):
    app_name: str = "AI Job Agent"
    relevance_threshold: int = Field(default=60, ge=0, le=100)
    base_cv_path: Path = PROJECT_ROOT / "data" / "base_cv.json"
    gemini_api_key: str | None = Field(default_factory=lambda: getenv("GEMINI_API_KEY"))
    groq_api_key: str | None = Field(default_factory=lambda: getenv("GROQ_API_KEY"))
    gemini_scorer_model: str = "gemini-2.5-flash"
    gemini_resume_model: str = "gemini-2.5-flash"
    groq_scorer_model: str = "openai/gpt-oss-20b"
    groq_resume_model: str = "openai/gpt-oss-20b"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
