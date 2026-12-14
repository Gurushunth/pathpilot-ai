from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import User
from app.routers.students import get_student_profile_for_user, serialize_profile
from app.schemas import CareerRecommendation, CareerSelectRequest, StudentProfileOut
from app.services.career_service import career_service

router = APIRouter(prefix="/api/careers", tags=["Career Recommendations"])


@router.get("/catalog")
def list_careers_catalog():
    return {"careers": career_service.list_all_titles()}


@router.get("/recommend", response_model=list[CareerRecommendation])
def recommend_careers(
    top_k: int = 12,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    return career_service.recommend(profile, top_k=top_k)


@router.post("/select", response_model=StudentProfileOut)
def select_target_career(
    payload: CareerSelectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    catalog = {c["title"].lower(): c["title"] for c in career_service.list_all_titles()}
    chosen = catalog.get(payload.career_title.strip().lower())
    if not chosen:
        raise HTTPException(status_code=404, detail="Career not found in catalog")

    profile = get_student_profile_for_user(current_user, db)
    profile.target_career = chosen
    db.commit()
    db.refresh(profile)
    return serialize_profile(profile, db)
