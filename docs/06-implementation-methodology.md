# 6. Implementation Methodology

The platform was engineered incrementally in verifiable stages:

1. **Core Schema & Authentication First:** Defined SQLAlchemy models (`User`, `StudentProfile`, `Course`, `Enrollment`, `AdmissionLead`, `LearningPath`, `InterviewSession`), bcrypt hashing, and JWT role guards (`admin` vs `student`).
2. **Data & ML Pipeline Construction:** Created the SVCITM institutional knowledge base (`college_kb.json`), the 32-career catalog (`careers.json`), and `backend/ml/train_model.py` to generate 1,500 synthetic student records and train/evaluate candidate classifiers.
3. **Centralized LLM Prompt & Service Layer:** Isolated all Gemini prompt templates in `backend/app/prompts/` and built `GeminiService.generate_json()` to enforce Pydantic schema validation and provide graceful local fallbacks on missing API keys or transient errors.
4. **Module-by-Module Backend Routers:** Built and connected all 7 module routers around `readiness_service.py` so every action updates the Student Profile.
5. **Automated Backend Verification:** Added `pytest` coverage (`test_prediction.py`, `test_resume.py`, `test_api_flow.py`) validating ML risk detection, DOCX resume parsing, invalid file rejection, admission grounding, career ranking, learning paths, and mock interviews.
6. **Frontend & UX Assembly:** Built a responsive sidebar shell, Dark/Light theme provider, toast feedback system, and dedicated pages for every module, verified via `next build`.
