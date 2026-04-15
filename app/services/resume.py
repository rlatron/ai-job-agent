from app.models.job import BaseCV, JobPosting, TailoredResume
from app.services.llm_client import LLMClient
from app.utils.prompts import RESUME_SYSTEM_PROMPT, build_resume_prompt


class ResumeGenerator:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    def generate_resume(
        self,
        job: JobPosting,
        base_cv: BaseCV,
        matched_skills: list[str],
    ) -> TailoredResume:
        prompt = build_resume_prompt(
            job_title=job.title,
            company=job.company,
            job_description=job.description,
        )
        candidate_profile_json = base_cv.model_dump_json(indent=2)
        matched_skills_text = ", ".join(matched_skills) if matched_skills else "None identified"
        user_prompt = (
            f"{prompt}\n\n"
            f"Matched skills to emphasize: {matched_skills_text}\n"
            f"Candidate profile JSON:\n{candidate_profile_json}\n\n"
            "Return only structured data matching the requested schema."
        )
        return self.llm_client.parse_response(
            system_prompt=RESUME_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=TailoredResume,
        )
