from copy import deepcopy
import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from app.auth import get_current_user
from app.database import get_db
from app.models import AdvisorNudge, PlacementDrive, StudentProfile, User
from app.schemas import (
    EnrollmentOut,
    GitHubSyncRequest,
    NudgeOut,
    PlacementDriveOut,
    SkillQuizQuestion,
    SkillQuizSubmit,
    StudentProfileOut,
    StudentProfileUpdate,
)
from app.services.readiness_service import compute_readiness

router = APIRouter(prefix="/api/students", tags=["Student Profile"])

SKILL_QUIZ_BANK: dict[str, list[dict]] = {
    "python": [
        {
            "q": "Which data structure in Python guarantees O(1) average lookup by key?",
            "opts": ["list", "dict", "tuple", "deque"],
            "ans": 1,
        },
        {
            "q": "What does a Python generator function use to yield items lazily?",
            "opts": ["return", "yield", "async", "lambda"],
            "ans": 1,
        },
        {
            "q": "Which standard tool/pattern isolates project-specific Python dependencies?",
            "opts": ["venv / virtual environment", "global site-packages", "eval()", "pickle"],
            "ans": 0,
        },
    ],
    "sql": [
        {
            "q": "Which SQL clause filters grouped aggregate results (e.g., COUNT(*) > 5)?",
            "opts": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
            "ans": 1,
        },
        {
            "q": "What does an INNER JOIN return?",
            "opts": ["All rows from left table", "Only matching rows in both tables", "Cartesian product", "Only unmatched rows"],
            "ans": 1,
        },
        {
            "q": "Which database object speeds up SELECT queries on large tables at the cost of write overhead?",
            "opts": ["View", "Index", "Trigger", "Sequence"],
            "ans": 1,
        },
    ],
    "react": [
        {
            "q": "Which React hook runs side effects such as API calls after render?",
            "opts": ["useState", "useEffect", "useMemo", "useRef"],
            "ans": 1,
        },
        {
            "q": "Why should list items in React JSX have a stable `key` prop?",
            "opts": ["To style elements", "To help React reconcile added/removed/reordered items", "To encrypt props", "To enable SSR"],
            "ans": 1,
        },
        {
            "q": "What happens when component state is updated via a `useState` setter?",
            "opts": ["Page reloads", "Component schedules a re-render", "LocalStorage is cleared", "DOM is deleted"],
            "ans": 1,
        },
    ],
}


def _get_quiz_for_skill(skill: str) -> list[dict]:
    key = skill.strip().lower()
    if key in SKILL_QUIZ_BANK:
        return SKILL_QUIZ_BANK[key]
    return [
        {
            "q": f"In production engineering with {skill}, what is the most reliable way to verify correctness before deployment?",
            "opts": ["Skip testing", "Automated unit & integration tests", "Manual print statements only", "Disable error handling"],
            "ans": 1,
        },
        {
            "q": f"When debugging an issue in a {skill}-based module, what should you inspect first?",
            "opts": ["Reproducible input, logs, and stack trace", "Rewrite the whole app", "Ignore warnings", "Delete the database"],
            "ans": 0,
        },
        {
            "q": f"Which practice best improves maintainability of {skill} code in a team?",
            "opts": ["Hardcoding secrets", "Modular functions, clear naming, and version control", "Duplicating logic", "Zero documentation"],
            "ans": 1,
        },
    ]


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

    nudges = [
        NudgeOut.model_validate(n)
        for n in db.query(AdvisorNudge)
        .filter(AdvisorNudge.student_id == profile.id)
        .order_by(AdvisorNudge.created_at.desc())
        .limit(5)
        .all()
    ]

    student_skills_lower = {s.lower() for s in (profile.skills or [])}
    eligible_drives: list[PlacementDriveOut] = []
    for d in db.query(PlacementDrive).order_by(PlacementDrive.created_at.desc()).all():
        req_lower = [s.lower() for s in (d.required_skills or [])]
        skills_ok = (
            sum(1 for s in req_lower if s in student_skills_lower) >= max(1, len(req_lower) // 2)
            if req_lower
            else True
        )
        if profile.cgpa >= d.min_cgpa and readiness.overall_score >= d.min_readiness and skills_ok:
            eligible_drives.append(
                PlacementDriveOut(
                    id=d.id,
                    company=d.company,
                    role=d.role,
                    min_cgpa=d.min_cgpa,
                    min_readiness=d.min_readiness,
                    required_skills=d.required_skills or [],
                    package_lpa=d.package_lpa,
                    eligible_count=1,
                    eligible_students=[profile.user.full_name],
                    created_at=d.created_at,
                )
            )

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
        verified_skills=profile.verified_skills or [],
        github_username=profile.github_username,
        target_career=profile.target_career,
        resume_filename=profile.resume_filename,
        resume_score=profile.resume_score,
        resume_analysis_json=profile.resume_analysis_json,
        predicted_grade=profile.predicted_grade,
        at_risk=profile.at_risk,
        interview_avg_score=profile.interview_avg_score,
        readiness=readiness,
        enrollments=enrollments,
        nudges=nudges,
        eligible_drives=eligible_drives,
    )


def get_student_profile_for_user(user: User, db: Session) -> StudentProfile:
    if user.student_profile:
        return user.student_profile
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


@router.get("/skill-quiz/{skill}", response_model=list[SkillQuizQuestion])
def get_skill_quiz(skill: str, _: User = Depends(get_current_user)):
    qs = _get_quiz_for_skill(skill)
    return [
        SkillQuizQuestion(index=i, question=q["q"], options=q["opts"])
        for i, q in enumerate(qs)
    ]


@router.post("/skill-quiz/verify")
def verify_skill_quiz(
    payload: SkillQuizSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    qs = _get_quiz_for_skill(payload.skill)
    correct = sum(
        1
        for i, q in enumerate(qs)
        if i < len(payload.answers) and payload.answers[i] == q["ans"]
    )
    passed = correct >= 2
    if passed:
        verified = deepcopy(profile.verified_skills or [])
        if payload.skill not in verified:
            verified.append(payload.skill)
            profile.verified_skills = verified
            flag_modified(profile, "verified_skills")
        skills = deepcopy(profile.skills or [])
        if payload.skill not in skills:
            skills.append(payload.skill)
            profile.skills = skills
            flag_modified(profile, "skills")
        db.commit()

    return {
        "skill": payload.skill,
        "correct": correct,
        "total": len(qs),
        "passed": passed,
        "verified_skills": profile.verified_skills or [],
    }


@router.post("/sync-github")
def sync_github_profile(
    payload: GitHubSyncRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_student_profile_for_user(current_user, db)
    username = payload.username.strip().lstrip("@")
    detected_langs: list[str] = []
    repo_count = 0

    try:
        resp = httpx.get(
            f"https://api.github.com/users/{username}/repos",
            params={"per_page": 30, "sort": "updated"},
            headers={"Accept": "application/vnd.github+json", "User-Agent": "PathPilot-AI"},
            timeout=6.0,
        )
        if resp.status_code == 404:
            raise HTTPException(status_code=404, detail=f"GitHub user '{username}' not found.")
        if resp.status_code == 200:
            repos = resp.json()
            repo_count = len(repos)
            for r in repos:
                lang = r.get("language")
                if lang and lang not in detected_langs:
                    detected_langs.append(lang)
    except HTTPException:
        raise
    except Exception:
        # Offline/sandbox fallback
        detected_langs = ["Git", "Python"]

    merged_skills = list(dict.fromkeys((profile.skills or []) + detected_langs + ["Git"]))
    profile.skills = merged_skills
    profile.github_username = username
    flag_modified(profile, "skills")
    db.commit()
    db.refresh(profile)

    return {
        "github_username": username,
        "repos_scanned": repo_count,
        "detected_languages": detected_langs,
        "skills": profile.skills,
    }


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
