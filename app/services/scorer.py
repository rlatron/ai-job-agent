from app.models.job import BaseCV, JobPosting, JobScore
from app.services.llm_client import LLMClient
from app.utils.prompts import SCORING_SYSTEM_PROMPT, build_scoring_prompt


class JobScorer:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    def score_job(self, job: JobPosting, base_cv: BaseCV) -> JobScore:
        prompt = build_scoring_prompt(
            job_title=job.title,
            company=job.company,
            job_description=job.description,
            skills=base_cv.all_skills,
        )
        candidate_profile_json = base_cv.model_dump_json(indent=2)
        user_prompt = (
            f"{prompt}\n\n"
            f"Candidate profile JSON:\n{candidate_profile_json}\n\n"
            "Return only structured data matching the requested schema."
        )
        return self.llm_client.parse_response(
            system_prompt=SCORING_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=JobScore,
        )
