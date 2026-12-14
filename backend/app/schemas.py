from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


# --- Auth ---
class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    department: str = "Computer Science"
    semester: int = 6


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    student_id: Optional[int] = None

    model_config = {"from_attributes": True}


# --- Student Profile & Readiness ---
class ReadinessBreakdown(BaseModel):
    overall_score: float
    resume_component: float
    skill_coverage_component: float
    learning_progress_component: float
    interview_component: float
    resume_weight: float = 25.0
    skill_weight: float = 25.0
    learning_weight: float = 25.0
    interview_weight: float = 25.0
    next_action: str


class EnrollmentOut(BaseModel):
    id: int
    course_id: int
    course_code: str
    course_name: str
    credits: int
    marks: float
    attendance_pct: float
    grade: str


class NudgeOut(BaseModel):
    id: int
    student_id: int
    message: str
    sender_name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PlacementDriveCreate(BaseModel):
    company: str
    role: str
    min_cgpa: float = Field(default=6.5, ge=0.0, le=10.0)
    min_readiness: float = Field(default=50.0, ge=0.0, le=100.0)
    required_skills: list[str] = []
    package_lpa: str = "8 - 14 LPA"


class PlacementDriveOut(BaseModel):
    id: int
    company: str
    role: str
    min_cgpa: float
    min_readiness: float
    required_skills: list[str]
    package_lpa: str
    eligible_count: int = 0
    eligible_students: list[str] = []
    created_at: datetime


class StudentProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    roll_number: str
    department: str
    semester: int
    cgpa: float
    attendance_pct: float
    internal_marks: float
    assignment_scores: float
    study_hours: float
    participation_score: float
    interests: list[str]
    skills: list[str]
    verified_skills: list[str] = []
    github_username: Optional[str] = None
    target_career: Optional[str] = None
    resume_filename: Optional[str] = None
    resume_score: Optional[float] = None
    resume_analysis_json: Optional[dict[str, Any]] = None
    predicted_grade: Optional[str] = None
    at_risk: bool = False
    interview_avg_score: Optional[float] = None
    readiness: Optional[ReadinessBreakdown] = None
    enrollments: list[EnrollmentOut] = []
    nudges: list[NudgeOut] = []
    eligible_drives: list[PlacementDriveOut] = []


class StudentProfileUpdate(BaseModel):
    department: Optional[str] = None
    semester: Optional[int] = Field(default=None, ge=1, le=8)
    cgpa: Optional[float] = Field(default=None, ge=0.0, le=10.0)
    attendance_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    internal_marks: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    assignment_scores: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    study_hours: Optional[float] = Field(default=None, ge=0.0, le=80.0)
    participation_score: Optional[float] = Field(default=None, ge=0.0, le=10.0)
    interests: Optional[list[str]] = None
    skills: Optional[list[str]] = None
    target_career: Optional[str] = None


# --- Module 1: Admission Assistant ---
class AdmissionChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)


class AdmissionSource(BaseModel):
    id: str
    title: str
    category: str
    score: float


class AdmissionChatResponse(BaseModel):
    answer: str
    grounded: bool
    sources: list[AdmissionSource]
    suggested_questions: list[str]
    llm_used: str


class AdmissionLeadCreate(BaseModel):
    full_name: str = Field(..., min_length=2)
    email: str = Field(..., min_length=3)
    phone: str = Field(..., min_length=6)
    program_interest: str
    qualification: str
    score_pct: float = Field(..., ge=0.0, le=100.0)
    notes: Optional[str] = None


class AdmissionLeadOut(BaseModel):
    id: int
    application_ref: str
    full_name: str
    email: str
    phone: str
    program_interest: str
    qualification: str
    score_pct: float
    notes: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Module 2: Smart Student Management ---
class StudentCreateAdmin(BaseModel):
    full_name: str
    email: str
    password: str = "student123"
    roll_number: str
    department: str
    semester: int = Field(default=1, ge=1, le=8)
    cgpa: float = Field(default=7.5, ge=0.0, le=10.0)
    attendance_pct: float = Field(default=85.0, ge=0.0, le=100.0)
    internal_marks: float = Field(default=75.0, ge=0.0, le=100.0)
    assignment_scores: float = Field(default=78.0, ge=0.0, le=100.0)
    study_hours: float = Field(default=14.0, ge=0.0, le=80.0)
    participation_score: float = Field(default=7.5, ge=0.0, le=10.0)


class CourseCreate(BaseModel):
    code: str
    name: str
    department: str
    semester: int = 1
    credits: int = 4
    instructor: str = "Faculty"


class CourseOut(BaseModel):
    id: int
    code: str
    name: str
    department: str
    semester: int
    credits: int
    instructor: str

    model_config = {"from_attributes": True}


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int
    marks: float = Field(default=75.0, ge=0.0, le=100.0)
    attendance_pct: float = Field(default=85.0, ge=0.0, le=100.0)


class EnrollmentUpdate(BaseModel):
    marks: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    attendance_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)


# --- Module 3: Performance Prediction ---
class PerformancePredictRequest(BaseModel):
    student_id: Optional[int] = None
    attendance_pct: float = Field(..., ge=0.0, le=100.0)
    internal_marks: float = Field(..., ge=0.0, le=100.0)
    assignment_scores: float = Field(..., ge=0.0, le=100.0)
    study_hours: float = Field(..., ge=0.0, le=80.0)
    previous_gpa: float = Field(..., ge=0.0, le=10.0)
    participation_score: float = Field(..., ge=0.0, le=10.0)
    save_to_profile: bool = True


class FactorContribution(BaseModel):
    feature: str
    label: str
    value: float
    cohort_mean: float
    importance: float
    impact_score: float
    direction: str  # "positive" | "negative"


class PerformancePredictResponse(BaseModel):
    predicted_grade: str
    predicted_result: str  # Distinction | Pass | At-Risk
    at_risk: bool
    at_risk_probability: float
    pass_probability: float
    confidence: float
    top_factors: list[FactorContribution]
    suggestions: list[str]
    model_metrics: dict[str, Any]
    llm_used: str


# --- Module 4: AI Resume Analyzer ---
class BulletRewrite(BaseModel):
    original: str
    improved: str
    reason: str


class ATSBreakdown(BaseModel):
    keywords: float
    formatting: float
    sections: float
    quantified_achievements: float


class ResumeAnalysisResponse(BaseModel):
    filename: str
    ats_score: float
    breakdown: ATSBreakdown
    target_role: str
    extracted_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    education: list[str]
    projects: list[str]
    experience: list[str]
    bullet_rewrites: list[BulletRewrite]
    summary_feedback: str
    jd_match_pct: Optional[float] = None
    jd_missing_skills: list[str] = []
    saved_to_profile: bool
    llm_used: str


class SkillQuizQuestion(BaseModel):
    index: int
    question: str
    options: list[str]


class SkillQuizSubmit(BaseModel):
    skill: str
    answers: list[int]


class GitHubSyncRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)


class NudgeCreate(BaseModel):
    student_id: int
    message: str = Field(..., min_length=3, max_length=1000)


# --- Module 5: Career Recommendation Engine ---
class CareerRecommendation(BaseModel):
    id: str
    title: str
    category: str
    match_pct: float
    salary_range: str
    growth_outlook: str
    description: str
    required_skills: list[str]
    matched_skills: list[str]
    skill_gaps: list[str]
    why_it_fits: str
    is_target: bool = False


class CareerSelectRequest(BaseModel):
    career_title: str


# --- Module 6: Learning Path Generator ---
class LearningResource(BaseModel):
    title: str
    platform: str
    url: str


class LearningWeek(BaseModel):
    week_number: int
    title: str
    topics: list[str]
    mini_project: str
    free_resources: list[LearningResource]
    estimated_hours: int
    completed: bool = False


class LearningPathGenerateRequest(BaseModel):
    career_title: Optional[str] = None
    weeks_count: int = Field(default=6, ge=3, le=12)


class LearningPathOut(BaseModel):
    id: int
    career_title: str
    skill_gaps: list[str]
    weeks: list[LearningWeek]
    progress_pct: float
    source: str
    updated_at: datetime


class LearningWeekToggleRequest(BaseModel):
    week_number: int
    completed: bool


# --- Module 7: AI Interview Prep Assistant ---
class InterviewStartRequest(BaseModel):
    target_role: Optional[str] = None
    difficulty: str = Field(default="Medium", pattern="^(Easy|Medium|Hard)$")
    total_questions: int = Field(default=5, ge=3, le=8)


class InterviewQuestionItem(BaseModel):
    index: int
    category: str  # Technical | HR | Behavioral
    question: str
    answer: Optional[str] = None
    clarity: Optional[float] = None
    correctness: Optional[float] = None
    depth: Optional[float] = None
    overall: Optional[float] = None
    feedback: Optional[str] = None
    model_answer: Optional[str] = None


class InterviewSessionOut(BaseModel):
    id: int
    target_role: str
    difficulty: str
    status: str
    questions: list[InterviewQuestionItem]
    average_score: Optional[float] = None
    summary: Optional[dict[str, Any]] = None
    created_at: datetime


class InterviewAnswerRequest(BaseModel):
    answer: str = Field(..., min_length=5, max_length=4000)
