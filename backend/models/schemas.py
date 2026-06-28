from datetime import datetime

from pydantic import BaseModel, Field


# --- Sub-schemas: Experience & Education ---

class ExperienceEntry(BaseModel):
    company: str
    title: str
    start_date: str
    end_date: str | None = None
    location: str | None = None
    bullets: list[str] = []


class EducationEntry(BaseModel):
    institution: str
    degree: str
    field: str | None = None
    graduation_year: str | None = None


# --- Sub-schemas: Projects, Certifications, Languages ---

class ProjectEntry(BaseModel):
    name: str
    description: str | None = None
    technologies: list[str] = []
    url: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    bullets: list[str] = []


class CertificationEntry(BaseModel):
    name: str
    issuer: str
    date: str | None = None
    credential_id: str | None = None


class LanguageEntry(BaseModel):
    name: str
    proficiency: str  # e.g. Native | Fluent | Intermediate | Basic


# --- Sub-schema: Job Preferences (user-declared, not parsed from resume) ---

class JobPreferences(BaseModel):
    desired_titles: list[str] = []
    desired_locations: list[str] = []
    work_type: str | None = None        # remote | hybrid | onsite
    employment_type: str | None = None  # full-time | part-time | contract
    salary_min: int | None = None
    salary_currency: str | None = None  # e.g. USD, INR
    open_to_relocation: bool = False
    industries: list[str] = []


# --- ApplicantProfile ---

class ProfileCreate(BaseModel):
    name: str
    email: str
    phone: str | None = None
    location: str | None = None
    summary: str | None = None
    skills: list[str] = []
    experience: list[ExperienceEntry] = []
    education: list[EducationEntry] = []
    projects: list[ProjectEntry] = []
    certifications: list[CertificationEntry] = []
    languages: list[LanguageEntry] = []
    preferences: JobPreferences = Field(default_factory=JobPreferences)


class ProfileUpdate(ProfileCreate):
    pass


class ProfileOut(ProfileCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Job ---

class JobCreate(BaseModel):
    url: str
    title: str | None = None
    company: str | None = None
    description: str | None = None


class MatchAnalysis(BaseModel):
    score: float  # 0.0 – 1.0
    matched_skills: list[str]
    missing_skills: list[str]
    strengths: list[str]
    gaps: list[str]
    recommendation: str


class JobOut(BaseModel):
    id: int
    url: str
    title: str | None
    company: str | None
    description: str | None
    ats_type: str
    match_score: float | None
    match_analysis: MatchAnalysis | None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- Application ---

class ApplicationOut(BaseModel):
    id: int
    job_id: int
    profile_id: int
    tailored_resume: str | None
    cover_letter: str | None
    status: str
    notes: str | None
    applied_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True
