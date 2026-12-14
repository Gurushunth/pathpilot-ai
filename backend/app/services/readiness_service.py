import json
from pathlib import Path
from typing import Optional

from sqlalchemy.orm import Session

from app.models import LearningPath, StudentProfile
from app.schemas import ReadinessBreakdown

CAREERS_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "careers.json"


def _load_careers() -> list[dict]:
    with CAREERS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_readiness(profile: StudentProfile, db: Session) -> ReadinessBreakdown:
    """Compute unified Career Readiness Score (0-100) from all 4 student pillars."""
    resume_comp = round(min(max(profile.resume_score or 0.0, 0.0), 100.0), 1)

    # Skill coverage against target career (or average core skills if no target yet)
    student_skills_lower = {s.strip().lower() for s in (profile.skills or []) if s.strip()}
    skill_cov = 0.0
    if profile.target_career:
        careers = _load_careers()
        match = next(
            (c for c in careers if c["title"].lower() == profile.target_career.lower()),
            None,
        )
        if match:
            req = [s.lower() for s in match.get("required_skills", [])]
            if req:
                covered = sum(1 for s in req if s in student_skills_lower)
                skill_cov = round((covered / len(req)) * 100.0, 1)
    elif student_skills_lower:
        skill_cov = round(min(len(student_skills_lower) * 10.0, 100.0), 1)

    # Latest learning path progress
    latest_lp: Optional[LearningPath] = (
        db.query(LearningPath)
        .filter(LearningPath.student_id == profile.id)
        .order_by(LearningPath.updated_at.desc())
        .first()
    )
    learning_comp = round(latest_lp.progress_pct if latest_lp else 0.0, 1)

    # Mock interview average (stored on 0-100 scale)
    interview_comp = round(min(max(profile.interview_avg_score or 0.0, 0.0), 100.0), 1)

    overall = round(
        0.25 * resume_comp
        + 0.25 * skill_cov
        + 0.25 * learning_comp
        + 0.25 * interview_comp,
        1,
    )

    if not profile.resume_filename:
        next_action = "Upload your resume in AI Resume Analyzer to extract skills and compute your ATS score."
    elif not profile.target_career:
        next_action = "Choose a Target Career in Career Recommendations to anchor your skill gap analysis."
    elif not latest_lp:
        next_action = f"Generate a Personalized Learning Path for {profile.target_career}."
    elif (profile.interview_avg_score or 0.0) == 0.0:
        next_action = f"Take a tailored Mock Interview for {profile.target_career} to benchmark readiness."
    elif learning_comp < 100.0:
        next_action = "Complete remaining weekly milestones in your Personalized Learning Path."
    else:
        next_action = "You are career-ready! Practice Hard-level mock interviews to stay sharp."

    return ReadinessBreakdown(
        overall_score=overall,
        resume_component=resume_comp,
        skill_coverage_component=skill_cov,
        learning_progress_component=learning_comp,
        interview_component=interview_comp,
        next_action=next_action,
    )
