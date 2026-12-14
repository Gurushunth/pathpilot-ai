from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import StudentProfile, User
from app.routers.students import get_student_profile_for_user
from app.schemas import PerformancePredictRequest, PerformancePredictResponse
from app.services.prediction_service import prediction_service

router = APIRouter(prefix="/api/prediction", tags=["Performance Prediction"])


@router.get("/metrics")
def model_metrics():
    return prediction_service.get_metrics()


@router.post("/predict", response_model=PerformancePredictResponse)
def predict_performance(
    payload: PerformancePredictRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = prediction_service.predict(payload)

    if payload.save_to_profile:
        target_profile = None
        if payload.student_id is not None:
            if current_user.role != "admin" and (
                not current_user.student_profile or current_user.student_profile.id != payload.student_id
            ):
                raise HTTPException(status_code=403, detail="Cannot update another student's profile")
            target_profile = db.query(StudentProfile).filter(StudentProfile.id == payload.student_id).first()
        else:
            target_profile = get_student_profile_for_user(current_user, db)

        if target_profile:
            target_profile.attendance_pct = payload.attendance_pct
            target_profile.internal_marks = payload.internal_marks
            target_profile.assignment_scores = payload.assignment_scores
            target_profile.study_hours = payload.study_hours
            target_profile.cgpa = payload.previous_gpa
            target_profile.participation_score = payload.participation_score
            target_profile.predicted_grade = result.predicted_grade
            target_profile.at_risk = result.at_risk
            db.commit()

    return result
