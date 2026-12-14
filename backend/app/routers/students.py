from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import StudentProfile, User
from app.schemas import EnrollmentOut, StudentProfileOut, StudentProfileUpdate
from app.services.readiness_service import compute_readiness

router = APIRouter(prefix="/api/students", tags=["Student Profile"])


def serialize_profile(profile: StudentProfile, db: Session) -> StudentProfileOut:
    enrollments = [
        EnrollmentOut(
            id=e.id,
            course_id=e.course_id,
            course_code=e.course.code,
            course_name=e.course.name,
            credits=e.course.credits,
            marks=e.marks,
            attendance_pct=e.attendance_pct,
            grade=e.grade,
        )
        for e in profile.enrollments
    ]
    readiness = compute_readiness(profile, db)
    return StudentProfileOut(
        id=profile.id,
        user_id=profile.user_id,
        full_name=profile.user.full_name,
        email=profile.user.email,
        roll_number=profile.roll_number,
        department=profile.department,
        semester=profile.semester,
        cgpa=profile.cgpa,
        attendance_pct=profile.attendance_pct,
        internal_marks=profile.internal_marks,
        assignment_scores=profile.assignment_scores,
        study_hours=profile.study_hours,
        participation_score=profile.participation_score,
        interests=profile.interests or [],
        skills=profile.skills or [],
        target_career=profile.target_career,
        resume_filename=profile.resume_filename,
        resume_score=profile.resume_score,
        resume_analysis_json=profile.resume_analysis_json,
        predicted_grade=profile.predicted_grade,
        at_risk=profile.at_risk,
        interview_avg_score=profile.interview_avg_score,
        readiness=readiness,
        enrollments=enrollments,
    )


def get_student_profile_for_user(user: User, db: Session) -> StudentProfile:
    if user.student_profile:
        return user.student_profile
    # If admin accesses a student-centric module, fall back to first student profile for demo convenience
    if user.role == "admin":
        first = db.query(StudentProfile).order_by(StudentProfile.id.asc()).first()
        if first:
            return first
    raise HTTPException(status_code=404, detail="Student profile not found.")


@router.get("/me", response_model=StudentProfileOut)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    return serialize_profile(profile, db)


@router.patch("/me", response_model=StudentProfileOut)
def update_my_profile(
    payload: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    update_data = payload.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(profile, key, val)
    db.commit()
    db.refresh(profile)
    return serialize_profile(profile, db)


@router.get("/{student_id}", response_model=StudentProfileOut)
def get_student_by_id(
    student_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.id == student_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Student not found")
    if current_user.role != "admin" and profile.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return serialize_profile(profile, db)
