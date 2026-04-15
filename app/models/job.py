from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class PersonalInfo(BaseModel):
    name: str
    title: str
    location: str
    email: str
    phone: str
    linkedin: str
    github: str


class SkillGroups(BaseModel):
    languages: list[str] = Field(default_factory=list)
    frameworks: list[str] = Field(default_factory=list)
    databases: list[str] = Field(default_factory=list)
    data_ai: list[str] = Field(default_factory=list)
    architecture: list[str] = Field(default_factory=list)
    devops: list[str] = Field(default_factory=list)
    methodologies: list[str] = Field(default_factory=list)

    def flattened(self) -> list[str]:
        values = [
            *self.languages,
            *self.frameworks,
            *self.databases,
            *self.data_ai,
            *self.architecture,
            *self.devops,
            *self.methodologies,
        ]
        seen: set[str] = set()
        ordered_values: list[str] = []
        for value in values:
            key = value.lower()
            if key not in seen:
                seen.add(key)
                ordered_values.append(value)
        return ordered_values


class ExperienceItem(BaseModel):
    company: str
    role: str
    location: str
    start_date: str
    end_date: str
    technologies: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)

    @property
    def highlights(self) -> list[str]:
        return self.achievements


class EducationItem(BaseModel):
    degree: str
    institution: str
    location: str
    start_date: str
    end_date: str
    details: list[str] = Field(default_factory=list)


class LanguageItem(BaseModel):
    language: str
    level: str


class BaseCV(BaseModel):
    personal_info: PersonalInfo
    summary: str
    skills: SkillGroups
    experience: list[ExperienceItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    languages: list[LanguageItem] = Field(default_factory=list)

    @property
    def name(self) -> str:
        return self.personal_info.name

    @property
    def title(self) -> str:
        return self.personal_info.title

    @property
    def all_skills(self) -> list[str]:
        return self.skills.flattened()


class JobPosting(BaseModel):
    title: str
    company: str
    description: str
    location: str | None = None
    source_url: HttpUrl | None = None


class ProcessJobsRequest(BaseModel):
    jobs: list[JobPosting] = Field(default_factory=list, min_length=1)


class JobScore(BaseModel):
    value: int = Field(ge=0, le=100)
    reasoning: str
    matched_skills: list[str] = Field(default_factory=list)


class TailoredResume(BaseModel):
    headline: str
    summary: str
    highlighted_skills: list[str] = Field(default_factory=list)
    relevant_experience: list[str] = Field(default_factory=list)


class ProcessedJobResult(BaseModel):
    job: JobPosting
    score: JobScore
    relevant: bool
    tailored_resume: TailoredResume | None = None
    status: Literal["processed"] = "processed"


class ProcessJobsResponse(BaseModel):
    total_jobs: int
    relevant_jobs: int
    results: list[ProcessedJobResult] = Field(default_factory=list)
