from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="student")  # 'admin' or 'student'
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student_profile = relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    roll_number = Column(String(64), unique=True, index=True, nullable=False)
    department = Column(String(128), nullable=False, default="Computer Science")
    semester = Column(Integer, nullable=False, default=6)
    cgpa = Column(Float, nullable=False, default=7.5)
    attendance_pct = Column(Float, nullable=False, default=82.0)
    internal_marks = Column(Float, nullable=False, default=75.0)
    assignment_scores = Column(Float, nullable=False, default=78.0)
    study_hours = Column(Float, nullable=False, default=14.0)
    participation_score = Column(Float, nullable=False, default=7.5)

    interests = Column(JSON, nullable=False, default=list)
    skills = Column(JSON, nullable=False, default=list)
    verified_skills = Column(JSON, nullable=False, default=list)
    github_username = Column(String(128), nullable=True)
    target_career = Column(String(255), nullable=True)

    resume_filename = Column(String(255), nullable=True)
    resume_score = Column(Float, nullable=True)
    resume_analysis_json = Column(JSON, nullable=True)

    predicted_grade = Column(String(16), nullable=True)
    at_risk = Column(Boolean, nullable=False, default=False)
    interview_avg_score = Column(Float, nullable=True)

    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="student_profile")
    enrollments = relationship(
        "Enrollment", back_populates="student", cascade="all, delete-orphan"
    )
    learning_paths = relationship(
        "LearningPath", back_populates="student", cascade="all, delete-orphan"
    )
    interview_sessions = relationship(
        "InterviewSession", back_populates="student", cascade="all, delete-orphan"
    )


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    department = Column(String(128), nullable=False)
    semester = Column(Integer, nullable=False, default=1)
    credits = Column(Integer, nullable=False, default=4)
    instructor = Column(String(255), nullable=False, default="Faculty")

    enrollments = relationship(
        "Enrollment", back_populates="course", cascade="all, delete-orphan"
    )


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    marks = Column(Float, nullable=False, default=0.0)
    attendance_pct = Column(Float, nullable=False, default=0.0)
    grade = Column(String(8), nullable=False, default="B")

    student = relationship("StudentProfile", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")


class AdmissionLead(Base):
    __tablename__ = "admission_leads"

    id = Column(Integer, primary_key=True, index=True)
    application_ref = Column(String(32), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    phone = Column(String(64), nullable=False)
    program_interest = Column(String(255), nullable=False)
    qualification = Column(String(255), nullable=False)
    score_pct = Column(Float, nullable=False)
    notes = Column(Text, nullable=True)
    status = Column(String(32), nullable=False, default="Submitted")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    career_title = Column(String(255), nullable=False)
    skill_gaps = Column(JSON, nullable=False, default=list)
    weeks_json = Column(JSON, nullable=False, default=list)
    progress_pct = Column(Float, nullable=False, default=0.0)
    source = Column(String(64), nullable=False, default="gemini")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    student = relationship("StudentProfile", back_populates="learning_paths")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    target_role = Column(String(255), nullable=False)
    difficulty = Column(String(32), nullable=False, default="Medium")
    status = Column(String(32), nullable=False, default="in_progress")
    questions_json = Column(JSON, nullable=False, default=list)
    average_score = Column(Float, nullable=True)
    summary_json = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("StudentProfile", back_populates="interview_sessions")


class AdvisorNudge(Base):
    __tablename__ = "advisor_nudges"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id"), nullable=False)
    message = Column(Text, nullable=False)
    sender_name = Column(String(255), nullable=False, default="Academic Advisor")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class PlacementDrive(Base):
    __tablename__ = "placement_drives"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    min_cgpa = Column(Float, nullable=False, default=6.5)
    min_readiness = Column(Float, nullable=False, default=50.0)
    required_skills = Column(JSON, nullable=False, default=list)
    package_lpa = Column(String(64), nullable=False, default="8 - 14 LPA")
    created_at = Column(DateTime(timezone=True), default=utcnow)
