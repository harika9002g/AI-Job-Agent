import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.db_models import ApplicantProfile, Job
from models.schemas import JobCreate, JobOut, MatchAnalysis
from services.ai.match_analyzer import analyze_match
from services.automation.runner import detect_ats
from api.profile import _to_out as profile_to_out

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/", response_model=JobOut)
def add_job(data: JobCreate, db: Session = Depends(get_db)):
    """Add a job URL to the queue. Detects ATS type from the URL."""
    existing = db.query(Job).filter(Job.url == data.url).first()
    if existing:
        raise HTTPException(status_code=409, detail="Job URL already exists.")

    ats_type = _detect_ats(data.url)
    job = Job(url=data.url, title=data.title, company=data.company, description=data.description, ats_type=ats_type)
    db.add(job)
    db.commit()
    db.refresh(job)
    return _to_out(job)


@router.get("/", response_model=list[JobOut])
def list_jobs(db: Session = Depends(get_db)):
    return [_to_out(j) for j in db.query(Job).all()]


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return _to_out(job)


@router.post("/{job_id}/analyze", response_model=JobOut)
def analyze_job(job_id: int, profile_id: int, db: Session = Depends(get_db)):
    """
    Run match analysis for a job against the given profile.
    Stores the score and analysis on the job record.
    """
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    if not job.description:
        raise HTTPException(status_code=400, detail="Job has no description. Pass 'description' when adding the job.")

    profile = db.get(ApplicantProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    profile_out = profile_to_out(profile)
    try:
        analysis: MatchAnalysis = analyze_match(profile_out, job.description)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    job.match_score = analysis.score
    job.match_analysis_json = json.dumps(analysis.model_dump())
    job.status = "analyzed"
    db.commit()
    db.refresh(job)
    return _to_out(job)


@router.delete("/{job_id}", status_code=204)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    db.delete(job)
    db.commit()


# --- Helpers ---

def _to_out(job: Job) -> JobOut:
    return JobOut(
        id=job.id,
        url=job.url,
        title=job.title,
        company=job.company,
        description=job.description,
        ats_type=job.ats_type,
        match_score=job.match_score,
        match_analysis=job.match_analysis,
        status=job.status,
        created_at=job.created_at,
    )
