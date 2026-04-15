from functools import lru_cache

from fastapi import APIRouter, Depends

from app.config import get_settings
from app.models.job import ProcessJobsRequest, ProcessJobsResponse
from app.services.llm_client import LLMClient
from app.services.pipeline import JobProcessorService
from app.services.resume import ResumeGenerator
from app.services.scorer import JobScorer

router = APIRouter(tags=["jobs"])


@lru_cache(maxsize=1)
def get_job_processor() -> JobProcessorService:
    settings = get_settings()
    llm_client = LLMClient(
        gemini_api_key=settings.gemini_api_key,
        groq_api_key=settings.groq_api_key,
        gemini_model=settings.gemini_scorer_model,
        groq_model=settings.groq_scorer_model,
    )
    return JobProcessorService(
        settings=settings,
        scorer=JobScorer(llm_client=llm_client),
        resume_generator=ResumeGenerator(
            llm_client=LLMClient(
                gemini_api_key=settings.gemini_api_key,
                groq_api_key=settings.groq_api_key,
                gemini_model=settings.gemini_resume_model,
                groq_model=settings.groq_resume_model,
            ),
        ),
    )


@router.post("/process-jobs", response_model=ProcessJobsResponse)
def process_jobs(
    payload: ProcessJobsRequest,
    processor: JobProcessorService = Depends(get_job_processor),
) -> ProcessJobsResponse:
    return processor.process_jobs(payload)
