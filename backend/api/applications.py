from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.db_models import Application, ApplicantProfile, Job
from models.schemas import ApplicationOut, MatchAnalysis
from services.ai.cover_letter import generate_cover_letter
from services.ai.resume_tailor import tailor_resume
from services.automation.base import ApplicationMaterials
from services.automation.runner import AutomationUnavailable, run_application
from api.profile import _to_out as profile_to_out

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/generate", response_model=ApplicationOut)
def generate_application(job_id: int, profile_id: int, db: Session = Depends(get_db)):
    """
    Full pipeline: match analysis must already be done on the job.
    Generates tailored resume + cover letter and saves as a draft application.
    """
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    if not job.match_analysis:
        raise HTTPException(
            status_code=400,
            detail="Run match analysis on this job first via POST /jobs/{id}/analyze.",
        )

    profile = db.get(ApplicantProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    profile_out = profile_to_out(profile)
    analysis = MatchAnalysis(**job.match_analysis)

    try:
        tailored = tailor_resume(profile_out, job.description or "", analysis)
        letter = generate_cover_letter(
            profile_out,
            job.title or "the role",
            job.company or "your company",
            job.description or "",
            analysis,
        )
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    app = Application(
        job_id=job_id,
        profile_id=profile_id,
        tailored_resume=tailored,
        cover_letter=letter,
        status="ready",
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return _to_out(app)


@router.post("/{application_id}/submit", response_model=ApplicationOut)
def submit_application(application_id: int, db: Session = Depends(get_db)):
    """Launch the browser bot and submit the application."""
    app = db.get(Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    if app.status not in ("ready", "failed"):
        raise HTTPException(status_code=400, detail=f"Cannot submit application in '{app.status}' status.")

    job = db.get(Job, app.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Associated job not found.")
    profile = db.get(ApplicantProfile, app.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Associated profile not found.")

    materials = ApplicationMaterials(
        tailored_resume=app.tailored_resume or "",
        cover_letter=app.cover_letter or "",
        profile_name=profile.name,
        profile_email=profile.email,
        profile_phone=profile.phone,
    )

    try:
        result = run_application(job.url, job.ats_type, materials)
    except AutomationUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))

    if result.success:
        app.status = "submitted"
        app.applied_at = datetime.utcnow()
        job.status = "applied"
    else:
        app.status = "failed"

    app.notes = result.message
    db.commit()
    db.refresh(app)
    return _to_out(app)


@router.get("/", response_model=list[ApplicationOut])
def list_applications(db: Session = Depends(get_db)):
    return [_to_out(a) for a in db.query(Application).all()]


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db)):
    app = db.get(Application, application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found.")
    return _to_out(app)


# --- Helper ---

def _to_out(app: Application) -> ApplicationOut:
    return ApplicationOut(
        id=app.id,
        job_id=app.job_id,
        profile_id=app.profile_id,
        tailored_resume=app.tailored_resume,
        cover_letter=app.cover_letter,
        status=app.status,
        notes=app.notes,
        applied_at=app.applied_at,
        created_at=app.created_at,
    )
