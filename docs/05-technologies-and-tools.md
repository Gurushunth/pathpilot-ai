# 5. Technologies and Tools Used

## Frontend
- **Next.js 15 (App Router) & React 19:** File-based routing across all 7 modules, dashboard, and auth pages.
- **TypeScript:** End-to-end typed API models and state management.
- **Tailwind CSS & shadcn/ui-style primitives:** Accessible, responsive components with class-based Dark/Light mode and toast notifications.
- **Recharts:** Radial Career Readiness gauge, Admin department/grade bar charts, and SHAP-style horizontal factor contribution charts.
- **Lucide React:** Consistent iconography across navigation and module cards.

## Backend
- **FastAPI & Uvicorn:** High-performance asynchronous REST API with automatic OpenAPI docs (`/docs`).
- **Pydantic v2 & pydantic-settings:** Strict request/response validation and `.env` configuration management.
- **SQLAlchemy 2 & SQLite:** Relational schema covering Users, StudentProfiles, Courses, Enrollments, AdmissionLeads, LearningPaths, and InterviewSessions.
- **python-jose & bcrypt:** Stateless JWT authentication and salted password hashing.

## AI, ML & Document Processing
- **scikit-learn, pandas, numpy, joblib:** `RandomForestClassifier` for academic performance/at-risk prediction and `TfidfVectorizer` + cosine similarity for grounded admission retrieval and career matching.
- **Google GenAI SDK (`google-genai`):** Structured JSON generation (`response_mime_type="application/json"`) powered by externalized prompt templates (`backend/app/prompts/*.txt`) with automatic schema validation and deterministic fallback.
- **pdfplumber & python-docx:** Multi-format resume text extraction.
- **pytest & httpx:** Automated API and ML endpoint test suite.
