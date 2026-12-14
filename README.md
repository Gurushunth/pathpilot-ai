# PathPilot AI

**AI-Powered Education & Career Intelligence Platform** — built for **SVC Buildathon 2026 (Problem Statement 01)**.

PathPilot AI guides a student continuously from their first college admission inquiry to verified career readiness, powered by a **Unified Student Profile** that connects academic records, machine learning performance forecasts, ATS resume intelligence, TF-IDF career matching, personalized learning roadmaps, and AI mock interviews.

---

## Key Features (7 Integrated Modules)

1. **AI Admission Assistant (`/admission`)**
   - Grounded Q&A chatbot over the SVCITM Knowledge Base (`backend/data/college_kb.json`) using TF-IDF retrieval + Google Gemini.
   - Strict guardrail: returns `"I don't know based on our official SVCITM admission knowledge base."` when queries fall outside retrieved context.
   - Clickable suggested questions and a **"Start Your Application"** lead-capture form stored in SQLite.

2. **Smart Student Management (`/management` & `/dashboard`)**
   - Role-based authentication (`admin` and `student` roles via JWT + bcrypt).
   - **Admin Console**: class-wide KPIs, Recharts analytics (department breakdown, grade distribution), search & department filters, Student/Course/Enrollment CRUD, Admission Leads view, and **bulk CSV import** with template download.
   - **Student Personal Dashboard**: unified Student Profile view, enrolled courses & marks, editable skills/interests, and the live **Career Readiness Score** gauge.

3. **Student Performance Prediction (`/performance`)**
   - Scikit-learn `RandomForestClassifier` trained on a 1,500-row synthetic student dataset (`backend/data/student_performance.csv`).
   - Outputs predicted outcome (`Distinction` / `Pass` / `At-Risk`), letter grade, class probabilities, and **SHAP-style directional factor contributions**.
   - Google Gemini generates 3 personalized, actionable improvement suggestions.

4. **AI Resume Analyzer (`/resume`)**
   - Extracts text from PDF (`pdfplumber`), DOCX (`python-docx`), and TXT resumes with graceful error handling for corrupt/empty files.
   - Computes a transparent **0–100 ATS Score** across 4 weighted pillars: Keywords (30), Formatting (20), Core Sections (25), and Quantified Achievements (25).
   - Compares extracted skills against a chosen target role, rewrites weak bullet points via Gemini, and syncs extracted skills & ATS score to the Student Profile.

5. **Career Recommendation Engine (`/careers`)**
   - Ranks 32 curated technology, engineering, and analytics careers (`backend/data/careers.json`) using TF-IDF cosine similarity + skill overlap + CGPA alignment.
   - Displays Match %, salary range, growth outlook, matched vs. gap skills, and "Why it fits" explanations.
   - Lets the student lock a **Target Career** onto their Student Profile.

6. **Personalized Learning Path Generator (`/learning`)**
   - Generates a structured week-by-week roadmap (topics, hands-on mini-projects, free curated resources, estimated hours) for the student's target career and skill gaps via Gemini structured JSON output.
   - Interactive weekly completion checkboxes and live progress bar that feed directly into Career Readiness.

7. **AI Interview Preparation Assistant (`/interview`)**
   - Runs one-question-at-a-time mock interviews (`Technical`, `Behavioral`, `HR`) tailored to the student's skills, learning path, and chosen difficulty (`Easy`, `Medium`, `Hard`).
   - Scores every answer on **Clarity**, **Correctness**, and **Depth** (0–10) with constructive feedback and a model answer, concluding with an end-of-session strengths/weak-areas report.

---

## Unified Student Profile & Career Readiness Score

Every module reads from and writes back to the Student Profile:

```
Admission Inquiry ──▶ Student Profile & Academic Marks ──▶ ML Risk Prediction
                             │
                             ▼
   AI Resume Analyzer (Skills & ATS Score 25%)
                             │
                             ▼
   Career Engine (Target Career Skill Coverage 25%)
                             │
                             ▼
   Learning Path (Weekly Milestone Progress 25%)
                             │
                             ▼
   AI Mock Interview (Average Interview Score 25%)
                             │
                             ▼
              Career Readiness Score (0–100%)
```

---

## System Architecture

```mermaid
flowchart LR
    U["Student / Admin Browser"] --> FE["Next.js 15 App Router<br/>Tailwind + shadcn/ui + Recharts"]
    FE -->|REST JSON + JWT| API["FastAPI Backend (Python)"]
    API --> AUTH["JWT + bcrypt Auth"]
    API --> DB[("SQLite via SQLAlchemy")]
    API --> ML["Scikit-Learn RandomForest<br/>+ TF-IDF Vectorizers"]
    API --> PARSE["pdfplumber + python-docx"]
    API --> LLM["Gemini Service Layer<br/>backend/app/prompts/*.txt"]
    LLM -->|Structured JSON + Fallback| GEM["Google Gemini API"]
```

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, shadcn/ui-style components, Recharts, Lucide Icons |
| **Backend** | FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn, python-jose (JWT), bcrypt |
| **Machine Learning & NLP** | scikit-learn (`RandomForestClassifier`, `TfidfVectorizer`, `cosine_similarity`), pandas, numpy, joblib |
| **Document Parsing** | pdfplumber, python-docx |
| **Generative AI** | Google GenAI SDK (`google-genai`) with centralized prompt templates & deterministic local fallback |
| **Testing** | pytest, FastAPI TestClient / httpx |

---

## Setup & Run Instructions

### 1. Configure Environment Variables
Copy `.env.example` to `.env` in the repository root and set your keys:
```bash
cp .env.example .env
```
Edit `.env` and add your `GEMINI_API_KEY` (optional: if omitted, PathPilot AI gracefully falls back to deterministic local responses so the entire demo remains functional offline).

### 2. One-Command Startup

**Windows (PowerShell):**
```powershell
.\start.ps1
```

**macOS / Linux:**
```bash
chmod +x start.sh
./start.sh
```

The startup script automatically creates the Python virtual environment, installs dependencies, trains the ML model (`backend/ml/performance_model.joblib`), seeds the SQLite database (`backend/scripts/seed.py`), and starts:
- **Frontend:** http://localhost:3000
- **Backend API & Swagger Docs:** http://localhost:8000/docs

### 3. Manual Setup (Optional)

**Backend:**
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Unix: source .venv/bin/activate
pip install -r requirements.txt
python ml/train_model.py
python scripts/seed.py
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### 4. Run Backend Tests
```bash
cd backend
.venv\Scripts\pytest -v   # or pytest -v
```

---

## Demo Credentials

| Role | Email | Password | Highlights |
|---|---|---|---|
| **Student** | `aarav@pathpilot.edu` | `student123` | Computer Science Sem 6, enrolled courses, starter skills, learning path & Readiness Score |
| **Student (High Achiever)** | `priya@pathpilot.edu` | `student123` | AI & DS Sem 6, high ATS & interview benchmarks |
| **Student (At-Risk)** | `dev@pathpilot.edu` | `student123` | Low attendance/marks profile for risk-flag demos |
| **Admin** | `admin@pathpilot.edu` | `admin123` | Class-wide analytics, Student/Course CRUD, CSV import, Admission Leads |

---

## Documentation & Screenshots

Detailed project documentation (12 report sections) is available under [`docs/`](./docs/):
- [`docs/01-project-overview.md`](./docs/01-project-overview.md) through [`docs/12-future-enhancements.md`](./docs/12-future-enhancements.md)
- Screenshots directory: [`docs/screenshots/`](./docs/screenshots/) (see [`docs/10-screenshots.md`](./docs/10-screenshots.md))
