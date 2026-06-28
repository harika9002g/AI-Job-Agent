import json
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class ApplicantProfile(Base):
    __tablename__ = "applicant_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50))
    location: Mapped[str | None] = mapped_column(String(255))
    summary: Mapped[str | None] = mapped_column(Text)

    # Stored as JSON strings
    skills_json: Mapped[str] = mapped_column(Text, default="[]")
    experience_json: Mapped[str] = mapped_column(Text, default="[]")
    education_json: Mapped[str] = mapped_column(Text, default="[]")
    projects_json: Mapped[str] = mapped_column(Text, default="[]")
    certifications_json: Mapped[str] = mapped_column(Text, default="[]")
    languages_json: Mapped[str] = mapped_column(Text, default="[]")
    preferences_json: Mapped[str] = mapped_column(Text, default="{}")

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    applications: Mapped[list["Application"]] = relationship(
        "Application", back_populates="profile", cascade="all, delete-orphan"
    )

    @property
    def skills(self) -> list[str]:
        return json.loads(self.skills_json)

    @property
    def experience(self) -> list[dict]:
        return json.loads(self.experience_json)

    @property
    def education(self) -> list[dict]:
        return json.loads(self.education_json)

    @property
    def projects(self) -> list[dict]:
        return json.loads(self.projects_json)

    @property
    def certifications(self) -> list[dict]:
        return json.loads(self.certifications_json)

    @property
    def languages(self) -> list[dict]:
        return json.loads(self.languages_json)

    @property
    def preferences(self) -> dict:
        return json.loads(self.preferences_json)


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    url: Mapped[str] = mapped_column(String(2048), unique=True)
    title: Mapped[str | None] = mapped_column(String(255))
    company: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    ats_type: Mapped[str] = mapped_column(String(50), default="generic")  # linkedin | generic

    match_score: Mapped[float | None] = mapped_column(Float)
    match_analysis_json: Mapped[str | None] = mapped_column(Text)

    status: Mapped[str] = mapped_column(String(50), default="pending")
    # pending | analyzed | applied | failed

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    applications: Mapped[list["Application"]] = relationship(
        "Application", back_populates="job", cascade="all, delete-orphan"
    )

    @property
    def match_analysis(self) -> dict | None:
        if self.match_analysis_json:
            return json.loads(self.match_analysis_json)
        return None


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_id: Mapped[int] = mapped_column(Integer, ForeignKey("jobs.id"))
    profile_id: Mapped[int] = mapped_column(Integer, ForeignKey("applicant_profiles.id"))

    tailored_resume: Mapped[str | None] = mapped_column(Text)
    cover_letter: Mapped[str | None] = mapped_column(Text)

    status: Mapped[str] = mapped_column(String(50), default="draft")
    # draft | ready | submitted | failed

    notes: Mapped[str | None] = mapped_column(Text)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    job: Mapped["Job"] = relationship("Job", back_populates="applications")
    profile: Mapped["ApplicantProfile"] = relationship(
        "ApplicantProfile", back_populates="applications"
    )
