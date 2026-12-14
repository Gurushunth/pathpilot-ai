from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import User
from app.routers.students import get_student_profile_for_user
from app.schemas import ResumeAnalysisResponse
from app.services.resume_service import resume_service

router = APIRouter(prefix="/api/resume", tags=["AI Resume Analyzer"])
SAMPLE_RESUME_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "sample_resume.docx"


def _save_resume_to_profile(
    analysis: ResumeAnalysisResponse,
    target_role: str,
    current_user: User,
    db: Session,
) -> ResumeAnalysisResponse:
    profile = get_student_profile_for_user(current_user, db)
    merged = list(dict.fromkeys((profile.skills or []) + analysis.extracted_skills))
    profile.skills = merged
    profile.resume_filename = analysis.filename
    profile.resume_score = analysis.ats_score
    profile.resume_analysis_json = analysis.model_dump()
    if not profile.target_career:
        profile.target_career = target_role
    db.commit()
    analysis.saved_to_profile = True
    return analysis


@router.post("/analyze", response_model=ResumeAnalysisResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    target_role: str = Form("AI / Machine Learning Engineer"),
    job_description: str = Form(""),
    save_to_profile: bool = Form(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analysis = await resume_service.analyze_upload(
        file=file, target_role=target_role, job_description=job_description
    )
    if save_to_profile:
        _save_resume_to_profile(analysis, target_role, current_user, db)
    return analysis


@router.post("/analyze-sample", response_model=ResumeAnalysisResponse)
def analyze_sample_resume(
    target_role: str = Form("AI / Machine Learning Engineer"),
    job_description: str = Form(""),
    save_to_profile: bool = Form(True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not SAMPLE_RESUME_PATH.exists():
        raise HTTPException(status_code=404, detail="Sample resume not found.")
    content = SAMPLE_RESUME_PATH.read_bytes()
    analysis = resume_service.analyze_bytes(
        filename="sample_resume.docx",
        content=content,
        target_role=target_role,
        job_description=job_description,
    )
    if save_to_profile:
        _save_resume_to_profile(analysis, target_role, current_user, db)
    return analysis
