from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import InterviewSession, LearningPath, User
from app.routers.students import get_student_profile_for_user
from app.schemas import (
    InterviewAnswerRequest,
    InterviewSessionOut,
    InterviewStartRequest,
)
from app.services.interview_service import interview_service

router = APIRouter(prefix="/api/interview", tags=["AI Interview Prep"])


@router.get("/sessions", response_model=list[InterviewSessionOut])
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    rows = (
        db.query(InterviewSession)
        .filter(InterviewSession.student_id == profile.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )
    return [interview_service.to_out(r) for r in rows]


@router.post("/start", response_model=InterviewSessionOut, status_code=201)
def start_interview(
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    target_role = (payload.target_role or profile.target_career or "Full-Stack Software Engineer").strip()
    latest_lp = (
        db.query(LearningPath)
        .filter(LearningPath.student_id == profile.id)
        .order_by(LearningPath.updated_at.desc())
        .first()
    )

    category, q_text = interview_service.generate_question(
        profile=profile,
        latest_lp=latest_lp,
        target_role=target_role,
        difficulty=payload.difficulty,
        index=0,
        previous_questions=[],
    )

    questions = [
        {
            "index": 0,
            "category": category,
            "question": q_text,
            "total_planned": payload.total_questions,
        }
    ]
    session = InterviewSession(
        student_id=profile.id,
        target_role=target_role,
        difficulty=payload.difficulty,
        status="in_progress",
        questions_json=questions,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return interview_service.to_out(session)


@router.post("/{session_id}/answer", response_model=InterviewSessionOut)
def submit_answer(
    session_id: int,
    payload: InterviewAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == session_id, InterviewSession.student_id == profile.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")
    if session.status == "completed":
        raise HTTPException(status_code=400, detail="Interview session is already completed")

    questions = list(session.questions_json or [])
    current_q = questions[-1]
    if current_q.get("answer"):
        raise HTTPException(status_code=400, detail="Current question already answered")

    total_planned = current_q.get("total_planned", 5)

    evaluation = interview_service.evaluate_answer(
        profile=profile,
        target_role=session.target_role,
        difficulty=session.difficulty,
        category=current_q["category"],
        question=current_q["question"],
        answer=payload.answer.strip(),
    )

    current_q["answer"] = payload.answer.strip()
    current_q.update(evaluation)
    questions[-1] = current_q

    if len(questions) >= total_planned:
        summary = interview_service.generate_summary(
            target_role=session.target_role,
            difficulty=session.difficulty,
            questions=questions,
        )
        session.status = "completed"
        session.summary_json = summary
        session.average_score = summary["avg_score_100"]

        # Update unified student profile average interview score
        completed_sessions = (
            db.query(InterviewSession)
            .filter(
                InterviewSession.student_id == profile.id,
                InterviewSession.status == "completed",
                InterviewSession.id != session.id,
            )
            .all()
        )
        scores = [s.average_score for s in completed_sessions if s.average_score is not None]
        scores.append(session.average_score)
        profile.interview_avg_score = round(sum(scores) / len(scores), 1)
    else:
        latest_lp = (
            db.query(LearningPath)
            .filter(LearningPath.student_id == profile.id)
            .order_by(LearningPath.updated_at.desc())
            .first()
        )
        prev_qs = [q["question"] for q in questions]
        next_cat, next_q = interview_service.generate_question(
            profile=profile,
            latest_lp=latest_lp,
            target_role=session.target_role,
            difficulty=session.difficulty,
            index=len(questions),
            previous_questions=prev_qs,
        )
        questions.append(
            {
                "index": len(questions),
                "category": next_cat,
                "question": next_q,
                "total_planned": total_planned,
            }
        )

    session.questions_json = questions
    db.commit()
    db.refresh(session)
    return interview_service.to_out(session)
