from unittest import SkipTest

from openai import APIStatusError, RateLimitError

from app.config import get_settings
from app.models.job import BaseCV, JobPosting, JobScore, ProcessJobsRequest, TailoredResume
from app.services.llm_client import LLMClient
from app.services.pipeline import JobProcessorService
from app.services.resume import ResumeGenerator
from app.services.scorer import JobScorer


class FakeJobScorer:
    def score_job(self, job: JobPosting, base_cv: BaseCV) -> JobScore:
        _ = (job, base_cv)
        return JobScore(
            value=92,
            reasoning="Strong overlap with backend and full stack experience.",
            matched_skills=["Java", "Python", "Vue.js 3", "Docker"],
        )


class FakeResumeGenerator:
    def generate_resume(
        self,
        job: JobPosting,
        base_cv: BaseCV,
        matched_skills: list[str],
    ) -> TailoredResume:
        _ = base_cv
        return TailoredResume(
            headline=f"Full Stack Engineer | Targeting {job.title}",
            summary=f"Tailored resume for {job.title} at {job.company}.",
            highlighted_skills=matched_skills,
            relevant_experience=[
                "Full Stack Engineer at NarrativaAI",
                "Software Engineer at Capgemini",
            ],
        )


def build_local_processor() -> JobProcessorService:
    settings = get_settings().model_copy(update={"relevance_threshold": 60})
    return JobProcessorService(
        settings=settings,
        scorer=FakeJobScorer(),
        resume_generator=FakeResumeGenerator(),
    )


def build_external_llm_processor() -> JobProcessorService:
    get_settings.cache_clear()
    base_settings = get_settings()
    if not base_settings.gemini_api_key and not base_settings.groq_api_key:
        raise SkipTest("Set GEMINI_API_KEY or GROQ_API_KEY in .env to run the external LLM integration test.")

    settings = base_settings.model_copy(update={"relevance_threshold": 0})
    return JobProcessorService(
        settings=settings,
        scorer=JobScorer(
            llm_client=LLMClient(
                gemini_api_key=settings.gemini_api_key,
                groq_api_key=settings.groq_api_key,
                gemini_model=settings.gemini_scorer_model,
                groq_model=settings.groq_scorer_model,
            ),
        ),
        resume_generator=ResumeGenerator(
            llm_client=LLMClient(
                gemini_api_key=settings.gemini_api_key,
                groq_api_key=settings.groq_api_key,
                gemini_model=settings.gemini_resume_model,
                groq_model=settings.groq_resume_model,
            ),
        ),
    )


def build_request() -> ProcessJobsRequest:
    return ProcessJobsRequest(
        jobs=[
            JobPosting(
                title="Full Stack Engineer",
                company="Example AI",
                description=(
                    "We are looking for a Full Stack Engineer with experience in Java, Python, "
                    "Vue.js, Airflow, REST APIs, microservices, Docker, and web scraping."
                ),
                location="Remote",
            )
        ]
    )


def test_process_jobs_with_local_fakes_returns_structured_results() -> None:
    processor = build_local_processor()

    response = processor.process_jobs(build_request())

    assert response.total_jobs == 1
    assert response.relevant_jobs == 1
    assert len(response.results) == 1

    result = response.results[0]
    assert result.score.value == 92
    assert result.score.reasoning
    assert result.relevant is True
    assert result.tailored_resume is not None
    assert result.tailored_resume.headline
    assert result.tailored_resume.highlighted_skills


def test_process_jobs_with_external_llm_returns_structured_results() -> None:
    processor = build_external_llm_processor()

    try:
        response = processor.process_jobs(build_request())
    except RateLimitError as exc:
        raise SkipTest(f"Groq quota unavailable for integration test: {exc}") from exc
    except APIStatusError as exc:
        if exc.status_code in {401, 402, 429}:
            raise SkipTest(f"External LLM integration unavailable for test run: {exc}") from exc
        raise
    except Exception as exc:
        if "quota" in str(exc).lower() or "credit" in str(exc).lower() or "rate limit" in str(exc).lower():
            raise SkipTest(f"External LLM quota unavailable for integration test: {exc}") from exc
        raise

    assert response.total_jobs == 1
    assert response.relevant_jobs == 1
    assert len(response.results) == 1

    result = response.results[0]
    assert 0 <= result.score.value <= 100
    assert result.score.reasoning
    assert result.relevant is True
    assert result.tailored_resume is not None
    assert result.tailored_resume.headline
    assert result.tailored_resume.summary
