from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.routers import (
    admission,
    auth,
    careers,
    interview,
    learning,
    management,
    prediction,
    resume,
    students,
)
from app.services.gemini_service import gemini_service

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Lightweight migration for new columns on existing SQLite DBs
        cols = [row[1] for row in db.execute(text("PRAGMA table_info(student_profiles)")).fetchall()]
        if "verified_skills" not in cols:
            db.execute(text("ALTER TABLE student_profiles ADD COLUMN verified_skills JSON DEFAULT '[]' NOT NULL"))
        if "github_username" not in cols:
            db.execute(text("ALTER TABLE student_profiles ADD COLUMN github_username VARCHAR(128)"))
        db.commit()

        from scripts.seed import seed_database

        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="PathPilot AI API",
    description="AI-Powered Education & Career Intelligence Platform (SVC Buildathon 2026)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(admission.router)
app.include_router(students.router)
app.include_router(management.router)
app.include_router(prediction.router)
app.include_router(resume.router)
app.include_router(careers.router)
app.include_router(learning.router)
app.include_router(interview.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "gemini_configured": gemini_service.is_configured,
        "gemini_model": settings.gemini_model,
    }
