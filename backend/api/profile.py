import json
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models.db_models import ApplicantProfile
from models.schemas import (
    CertificationEntry,
    EducationEntry,
    ExperienceEntry,
    JobPreferences,
    LanguageEntry,
    ProfileCreate,
    ProfileOut,
    ProfileUpdate,
    ProjectEntry,
)
from services.pdf_parser import parse_resume_pdf

router = APIRouter(prefix="/profile", tags=["profile"])


@router.post("/upload", response_model=ProfileOut)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a PDF resume. Parses it once and stores as a structured profile."""
    if not file.filename or not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        tmp_path = Path(tmp.name)

    try:
        parsed = parse_resume_pdf(tmp_path)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    finally:
        tmp_path.unlink(missing_ok=True)

    profile = _create_profile(db, parsed)
    return _to_out(profile)


@router.get("/", response_model=list[ProfileOut])
def list_profiles(db: Session = Depends(get_db)):
    return [_to_out(p) for p in db.query(ApplicantProfile).all()]


@router.get("/{profile_id}", response_model=ProfileOut)
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = db.get(ApplicantProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    return _to_out(profile)


@router.put("/{profile_id}", response_model=ProfileOut)
def update_profile(profile_id: int, data: ProfileUpdate, db: Session = Depends(get_db)):
    profile = db.get(ApplicantProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    profile.name = data.name
    profile.email = data.email
    profile.phone = data.phone
    profile.location = data.location
    profile.summary = data.summary
    profile.skills_json = json.dumps(list(data.skills))
    profile.experience_json = json.dumps([e.model_dump() for e in data.experience])
    profile.education_json = json.dumps([e.model_dump() for e in data.education])
    profile.projects_json = json.dumps([p.model_dump() for p in data.projects])
    profile.certifications_json = json.dumps([c.model_dump() for c in data.certifications])
    profile.languages_json = json.dumps([l.model_dump() for l in data.languages])
    profile.preferences_json = json.dumps(data.preferences.model_dump())
    db.commit()
    db.refresh(profile)
    return _to_out(profile)


@router.delete("/{profile_id}", status_code=204)
def delete_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = db.get(ApplicantProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")
    db.delete(profile)
    db.commit()


# --- Helpers ---

def _create_profile(db: Session, data: ProfileCreate) -> ApplicantProfile:
    profile = ApplicantProfile(
        name=data.name,
        email=data.email,
        phone=data.phone,
        location=data.location,
        summary=data.summary,
        skills_json=json.dumps(list(data.skills)),
        experience_json=json.dumps([e.model_dump() for e in data.experience]),
        education_json=json.dumps([e.model_dump() for e in data.education]),
        projects_json=json.dumps([p.model_dump() for p in data.projects]),
        certifications_json=json.dumps([c.model_dump() for c in data.certifications]),
        languages_json=json.dumps([l.model_dump() for l in data.languages]),
        preferences_json=json.dumps(data.preferences.model_dump()),
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def _to_out(profile: ApplicantProfile) -> ProfileOut:
    return ProfileOut(
        id=profile.id,
        name=profile.name,
        email=profile.email,
        phone=profile.phone,
        location=profile.location,
        summary=profile.summary,
        skills=profile.skills,
        experience=[ExperienceEntry(**e) for e in profile.experience],
        education=[EducationEntry(**e) for e in profile.education],
        projects=[ProjectEntry(**p) for p in profile.projects],
        certifications=[CertificationEntry(**c) for c in profile.certifications],
        languages=[LanguageEntry(**l) for l in profile.languages],
        preferences=JobPreferences(**profile.preferences),
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )
