SCORING_SYSTEM_PROMPT = """
You are an assistant that evaluates how relevant a job posting is to a candidate profile.
Return a structured score based only on the candidate CV and the job posting.
""".strip()

RESUME_SYSTEM_PROMPT = """
You tailor resumes using only facts from the base CV.
You may reorder and emphasize information, but you must not invent experience.
""".strip()


def build_scoring_prompt(job_title: str, company: str, job_description: str, skills: list[str]) -> str:
    skill_list = ", ".join(skills)
    return (
        f"Job title: {job_title}\n"
        f"Company: {company}\n"
        f"Job description: {job_description}\n"
        f"Candidate skills: {skill_list}\n"
        "Score relevance from 0 to 100 and explain the fit."
    )



def build_resume_prompt(job_title: str, company: str, job_description: str) -> str:
    return (
        f"Tailor the resume for the role {job_title} at {company}.\n"
        f"Job description: {job_description}\n"
        "Use only facts already present in the candidate CV."
    )
