# 4. System Architecture

PathPilot AI follows a clean three-tier architecture with a single-source-of-truth Student Profile and a centralized Gemini service layer.

```mermaid
flowchart TB
    subgraph Client["Frontend Layer (Next.js 15 App Router + TypeScript)"]
        UI["Responsive Sidebar Shell & Dark/Light Theme"]
        M1["Module 1: Admission Chat & Lead Form"]
        M2["Module 2: Admin Management & Student Dashboard"]
        M3["Module 3: Performance Predictor + Recharts"]
        M4["Module 4: AI Resume Analyzer"]
        M5["Module 5: Career Recommendation Engine"]
        M6["Module 6: Learning Path Roadmap"]
        M7["Module 7: AI Mock Interview"]
    end

    subgraph API["Backend Layer (FastAPI + Pydantic)"]
        AUTH["JWT Auth & Role Guard (Admin / Student)"]
        R["REST Routers (/api/*)"]
        READINESS["Career Readiness Calculator"]
        GEM["GeminiService (Prompts + Pydantic JSON Validation + Fallback)"]
        PARSE["Resume Parser (pdfplumber / python-docx)"]
        ML["Scikit-Learn Inference & TF-IDF Engines"]
    end

    subgraph Data["Data & Artifacts"]
        DB[("SQLite (SQLAlchemy ORM)")]
        KB["college_kb.json"]
        CAREERS["careers.json (32 Careers)"]
        JOBLIB["performance_model.joblib + model_metrics.json"]
    end

    EXT["Google Gemini API"]

    UI --> M1 & M2 & M3 & M4 & M5 & M6 & M7
    Client -->|HTTP JSON + Bearer JWT| R
    R --> AUTH
    R --> READINESS
    R --> GEM
    R --> PARSE
    R --> ML
    GEM <-->|Structured JSON| EXT
    R <--> DB
    ML --> KB & CAREERS & JOBLIB
```

### Data Integration Loop
- `StudentProfile` stores academic metrics, extracted `skills`, `interests`, `target_career`, `resume_score`, `predicted_grade`, `at_risk`, and `interview_avg_score`.
- `readiness_service.compute_readiness()` combines Resume ATS (25%), Target Career Skill Coverage (25%), Learning Path Completion (25%), and Mock Interview Average (25%) into a 0–100 score.
