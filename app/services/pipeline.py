import json
from pathlib import Path

from app.config import Settings
from app.models.job import BaseCV, ProcessJobsRequest, ProcessJobsResponse, ProcessedJobResult
from app.services.resume import ResumeGenerator
from app.services.scorer import JobScorer


class JobProcessorService:
    def __init__(
        self,
        settings: Settings,
        scorer: JobScorer,
        resume_generator: ResumeGenerator,
    ) -> None:
        self.settings = settings
        self.scorer = scorer
        self.resume_generator = resume_generator

    def process_jobs(self, request: ProcessJobsRequest) -> ProcessJobsResponse:
        base_cv = self._load_base_cv(self.settings.base_cv_path)
        results: list[ProcessedJobResult] = []

        for job in request.jobs:
            score = self.scorer.score_job(job=job, base_cv=base_cv)
            relevant = score.value >= self.settings.relevance_threshold
            tailored_resume = None

            if relevant:
                tailored_resume = self.resume_generator.generate_resume(
                    job=job,
                    base_cv=base_cv,
                    matched_skills=score.matched_skills,
                )

            results.append(
                ProcessedJobResult(
                    job=job,
                    score=score,
                    relevant=relevant,
                    tailored_resume=tailored_resume,
                )
            )

        relevant_jobs = sum(1 for result in results if result.relevant)
        return ProcessJobsResponse(
            total_jobs=len(results),
            relevant_jobs=relevant_jobs,
            results=results,
        )

    def _load_base_cv(self, path: Path) -> BaseCV:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return BaseCV.model_validate(data)
