# 9. API Integrations

## 9.1 External API Integration: Google Gemini API
- **SDK:** `google-genai` (`from google import genai`)
- **Service Wrapper:** `backend/app/services/gemini_service.py`
- **Configuration:** Reads `GEMINI_API_KEY` and `GEMINI_MODEL` (default `gemini-2.5-flash`) from environment variables; enforces `response_mime_type="application/json"` and validates every response against a Pydantic model.
- **Prompt Templates Directory:** `backend/app/prompts/`
  - `admission.txt` — Grounded Q&A synthesis strictly from retrieved KB chunks
  - `performance.txt` — 3 personalized study improvement recommendations
  - `resume.txt` — Structured resume extraction + weak bullet point rewrites
  - `learning_path.txt` — Week-by-week career learning roadmap generation
  - `interview.txt` — Adaptive question generation, answer evaluation (Clarity/Correctness/Depth), and summary report

## 9.2 Internal REST API Endpoints (FastAPI)

| Module | Method & Endpoint | Purpose |
|---|---|---|
| **Health** | `GET /api/health` | Service status & Gemini configuration check |
| **Auth** | `POST /api/auth/login`, `POST /api/auth/register`, `GET /api/auth/me` | JWT authentication & user session |
| **Admission** | `GET /api/admission/suggested`, `POST /api/admission/chat`, `POST /api/admission/apply`, `GET /api/admission/leads` | Grounded chatbot & lead capture |
| **Profile** | `GET /api/students/me`, `PATCH /api/students/me`, `GET /api/students/{id}` | Unified Student Profile & Career Readiness Score |
| **Management** | `GET /api/management/overview`, `GET/POST/DELETE /api/management/students`, `GET/POST/DELETE /api/management/courses`, `POST/PATCH /api/management/enrollments`, `POST /api/management/import-csv`, `GET /api/management/csv-template` | Admin analytics, CRUD & CSV import |
| **Prediction** | `GET /api/prediction/metrics`, `POST /api/prediction/predict` | ML prediction, factor impact & 3 AI tips |
| **Resume** | `POST /api/resume/analyze` | PDF/DOCX/TXT parsing, ATS score & skill sync |
| **Careers** | `GET /api/careers/catalog`, `GET /api/careers/recommend`, `POST /api/careers/select` | TF-IDF career ranking & target selection |
| **Learning** | `GET /api/learning/current`, `POST /api/learning/generate`, `PATCH /api/learning/{id}/progress` | Structured roadmap & progress tracking |
| **Interview** | `GET /api/interview/sessions`, `POST /api/interview/start`, `POST /api/interview/{id}/answer` | Adaptive mock interview & scoring |
