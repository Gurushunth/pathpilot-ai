from copy import deepcopy
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from app.auth import get_current_user
from app.database import get_db
from app.models import LearningPath, User
from app.routers.students import get_student_profile_for_user
from app.schemas import (
    LearningPathGenerateRequest,
    LearningPathOut,
    LearningWeekToggleRequest,
)
from app.services.learning_service import learning_service

router = APIRouter(prefix="/api/learning", tags=["Personalized Learning Path"])


@router.get("/current", response_model=LearningPathOut | None)
def get_current_learning_path(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    lp = (
        db.query(LearningPath)
        .filter(LearningPath.student_id == profile.id)
        .order_by(LearningPath.updated_at.desc())
        .first()
    )
    if not lp:
        return None
    return learning_service.to_out(lp)


@router.post("/generate", response_model=LearningPathOut, status_code=201)
def generate_learning_path(
    payload: LearningPathGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    career_title = (payload.career_title or profile.target_career or "").strip()
    if not career_title:
        raise HTTPException(
            status_code=400,
            detail="Please pick a target career first or pass career_title.",
        )

    profile.target_career = career_title
    skill_gaps, weeks, source = learning_service.generate_roadmap(
        profile=profile,
        career_title=career_title,
        weeks_count=payload.weeks_count,
    )

    lp = LearningPath(
        student_id=profile.id,
        career_title=career_title,
        skill_gaps=skill_gaps,
        weeks_json=[w.model_dump() for w in weeks],
        progress_pct=0.0,
        source=source,
    )
    db.add(lp)
    db.commit()
    db.refresh(lp)
    return learning_service.to_out(lp)


@router.patch("/{path_id}/progress", response_model=LearningPathOut)
def toggle_week_progress(
    path_id: int,
    payload: LearningWeekToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    lp = (
        db.query(LearningPath)
        .filter(LearningPath.id == path_id, LearningPath.student_id == profile.id)
        .first()
    )
    if not lp:
        raise HTTPException(status_code=404, detail="Learning path not found")

    weeks = deepcopy(lp.weeks_json or [])
    found = False
    for w in weeks:
        if w.get("week_number") == payload.week_number:
            w["completed"] = payload.completed
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Week number not found in learning path")

    completed_count = sum(1 for w in weeks if w.get("completed"))
    lp.weeks_json = weeks
    flag_modified(lp, "weeks_json")
    lp.progress_pct = round((completed_count / max(len(weeks), 1)) * 100.0, 1)
    db.commit()
    db.refresh(lp)
    return learning_service.to_out(lp)
