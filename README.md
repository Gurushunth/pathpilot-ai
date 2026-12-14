<div align="center">

# 🧭 PathPilot AI

### From *"Can I get admission?"* to *"I'm ready for the job."*

**One student profile. Seven connected AI modules. A single Career Readiness Score.**

*Built for SVC Buildathon 2026 · Problem Statement 01*

---

## 💡 The Idea

Most education tools solve one slice of a student's journey: admissions here, grades there, resumes somewhere else. **PathPilot AI connects them all.**

Every module reads from and writes back to a **Unified Student Profile**, so what you learn in one step (a skill from your resume, a gap from a career match, a score from a mock interview) instantly improves the next one.

> Admission → Academics → Risk Forecast → Resume → Career Match → Learning Path → Mock Interview → **Career Readiness**

---

## 🗺️ The Student Journey

| Step | Module | Route | What it does |
|:---:|---|---|---|
| 1️⃣ | **AI Admission Assistant** | `/admission` | Answers admission questions strictly from the SVCITM knowledge base and captures leads |
| 2️⃣ | **Smart Student Management** | `/management` · `/dashboard` | Role-based admin console and personal student dashboard |
| 3️⃣ | **Performance Prediction** | `/performance` | ML forecast of Distinction / Pass / At-Risk with explainable factors |
| 4️⃣ | **AI Resume Analyzer** | `/resume` | Transparent 0–100 ATS score, role comparison, bullet rewrites |
| 5️⃣ | **Career Recommendation Engine** | `/careers` | Ranks 32 careers by fit and lets you lock a target |
| 6️⃣ | **Learning Path Generator** | `/learning` | Week-by-week roadmap with projects, resources and progress tracking |
| 7️⃣ | **AI Interview Assistant** | `/interview` | Adaptive mock interviews scored on Clarity, Correctness and Depth |

---

## 🎯 Career Readiness Score

Four equally weighted pillars feed one live score (0–100%):

```
 📄 Resume & ATS Score ............ 25%
 🎯 Target Career Skill Coverage .. 25%
 📚 Learning Path Progress ........ 25%
 🎤 Mock Interview Average ........ 25%
 ─────────────────────────────────────
 🏁 Career Readiness Score ........ 0–100%
```

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    U([Student / Admin]) --> FE[Next.js 15 Frontend]
    FE -->|REST + JWT| API[FastAPI Backend]
    API --> DB[(SQLite via SQLAlchemy)]
    API --> ML[RandomForest Model<br/>performance_model.joblib]
    API --> NLP[TF-IDF Retrieval<br/>& Career Matching]
    API --> LLM[Google Gemini<br/>+ local fallback]
    NLP --> KB[(college_kb.json<br/>careers.json)]
    API --> DOC[pdfplumber · python-docx]
```

---

## ✨ Feature Deep Dive

<details>
<summary><b>🎓 AI Admission Assistant</b></summary>

- Grounded Q&A chatbot over the SVCITM Knowledge Base (`backend/data/college_kb.json`) using TF-IDF retrieval + Google Gemini.
- **Strict guardrail:** if a question falls outside the retrieved context, it replies *"I don't know based on our official SVCITM admission knowledge base."*
- Clickable suggested questions and a **Start Your Application** lead-capture form stored in SQLite.

</details>

<details>
<summary><b>🗂️ Smart Student Management</b></summary>

- Role-based authentication (admin and student) using JWT + bcrypt.
- **Admin Console:** class-wide KPIs, Recharts analytics (department breakdown, grade distribution), search and department filters, Student/Course/Enrollment CRUD, Admission Leads view, and bulk CSV import with a template download.
- **Student Dashboard:** unified profile, enrolled courses and marks, editable skills/interests, and the live Career Readiness gauge.

</details>

<details>
<summary><b>📈 Student Performance Prediction</b></summary>

- Scikit-learn `RandomForestClassifier` trained on a 1,500-row synthetic dataset (`backend/data/student_performance.csv`).
- Outputs predicted outcome (Distinction / Pass / At-Risk), letter grade, class probabilities, and SHAP-style directional factor contributions.
- Gemini generates 3 personalized, actionable improvement suggestions.

</details>

<details>
<summary><b>📄 AI Resume Analyzer</b></summary>

- Extracts text from PDF (pdfplumber), DOCX (python-docx) and TXT, with graceful handling of corrupt or empty files.
- Transparent **0–100 ATS Score** across 4 weighted pillars: Keywords (30), Formatting (20), Core Sections (25), Quantified Achievements (25).
- Compares extracted skills to a chosen target role, rewrites weak bullets via Gemini, and syncs skills and ATS score to the Student Profile.

</details>

<details>
<summary><b>🧠 Career Recommendation Engine</b></summary>

- Ranks 32 curated technology, engineering and analytics careers (`backend/data/careers.json`) using TF-IDF cosine similarity + skill overlap + CGPA alignment.
- Shows Match %, salary range, growth outlook, matched vs. gap skills, and a "Why it fits" explanation.
- Lets the student lock a **Target Career** onto their profile.

</details>

<details>
<summary><b>🛤️ Personalized Learning Path Generator</b></summary>

- Builds a structured week-by-week roadmap (topics, hands-on mini-projects, free curated resources, estimated hours) for the target career and skill gaps, using Gemini structured JSON output.
- Weekly completion checkboxes and a live progress bar feed directly into Career Readiness.

</details>

<details>
<summary><b>🎤 AI Interview Preparation Assistant</b></summary>

- One-question-at-a-time mock interviews (Technical, Behavioral, HR) tailored to the student's skills, learning path and chosen difficulty (Easy, Medium, Hard).
- Scores every answer on **Clarity, Correctness and Depth (0–10)** with feedback and a model answer, then closes with a strengths / weak-areas report.

</details>

---

## 🧰 Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, shadcn/ui-style components, Recharts, Lucide Icons |
| **Backend** | FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn, python-jose (JWT), bcrypt |
| **ML & NLP** | scikit-learn (RandomForestClassifier, TfidfVectorizer, cosine_similarity), pandas, numpy, joblib |
| **Document Parsing** | pdfplumber, python-docx |
| **Generative AI** | Google GenAI SDK (`google-genai`) with centralized prompt templates and a deterministic local fallback |
| **Testing** | pytest, FastAPI TestClient / httpx |

---

## 🚀 Quick Start

### 1. Configure environment variables

```bash
cp .env.example .env
```

Add your `GEMINI_API_KEY` to `.env`. It's optional: without it, PathPilot AI falls back to deterministic local responses so the whole demo still works offline.

### 2. One-command startup

**Windows (PowerShell)**
```powershell
.\start.ps1
```

**macOS / Linux**
```bash
chmod +x start.sh
./start.sh
```

The script creates the virtual environment, installs dependencies, trains the ML model (`backend/ml/performance_model.joblib`), seeds the SQLite database (`backend/scripts/seed.py`), and starts:

- 🌐 **Frontend:** http://localhost:3000
- ⚙️ **Backend API & Swagger Docs:** http://localhost:8000/docs

### 3. Manual setup (optional)

<details>
<summary>Show manual steps</summary>

**Backend**
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Unix: source .venv/bin/activate
pip install -r requirements.txt
python ml/train_model.py
python scripts/seed.py
uvicorn app.main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

</details>

### 4. Run backend tests

```bash
cd backend
.venv\Scripts\pytest -v   # or: pytest -v
```

---

## 🔑 Demo Credentials

| Role | Email | Password | Highlights |
|---|---|---|---|
| 🎓 Student | `aarav@pathpilot.edu` | `student123` | Computer Science Sem 6, enrolled courses, starter skills, learning path and Readiness Score |
| 🌟 Student (High Achiever) | `priya@pathpilot.edu` | `student123` | AI & DS Sem 6, high ATS and interview benchmarks |
| ⚠️ Student (At-Risk) | `dev@pathpilot.edu` | `student123` | Low attendance/marks profile for risk-flag demos |
| 🛡️ Admin | `admin@pathpilot.edu` | `admin123` | Class-wide analytics, Student/Course CRUD, CSV import, Admission Leads |

---

## 📚 Documentation & Screenshots

Full project documentation (12 report sections) lives in [`docs/`](https://github.com/Gurushunth/pathpilot-ai/blob/main/docs), from [01 · Project Overview](https://github.com/Gurushunth/pathpilot-ai/blob/main/docs/01-project-overview.md) to [12 · Future Enhancements](https://github.com/Gurushunth/pathpilot-ai/blob/main/docs/12-future-enhancements.md).

Screenshots are in [`docs/screenshots/`](https://github.com/Gurushunth/pathpilot-ai/blob/main/docs/screenshots) (see [10 · Screenshots](https://github.com/Gurushunth/pathpilot-ai/blob/main/docs/10-screenshots.md)).

---

<div align="center">

## 📬 Let's Connect

[![Gmail](https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:guruar0821@gmail.com)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/gurushunth-rajendran-02845a39b/)

<br/>

**© 2026 Gurushunth Rajendran. All rights reserved.**

</div>
