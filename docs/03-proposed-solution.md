# 3. Proposed Solution

**PathPilot AI** solves fragmentation through a **Unified Student Profile** backed by a modular FastAPI + Next.js architecture:

1. **Grounded AI Admission Assistant:** Uses TF-IDF cosine retrieval over the institutional JSON knowledge base (`college_kb.json`) paired with Google Gemini, strictly refusing out-of-scope questions (`"I don't know..."`) and capturing qualified applicant leads directly into the database.
2. **Smart Student Management:** Role-based portal offering Admin class-wide analytics, student/course/enrollment CRUD, and bulk CSV import alongside a Student personal dashboard.
3. **Explainable Performance Prediction:** A scikit-learn `RandomForestClassifier` trained on 1,500 student records predicts final standing (`Distinction`, `Pass`, `At-Risk`), computes SHAP-style deviation contributions per feature, and generates 3 tailored study recommendations via Gemini.
4. **AI Resume Analyzer:** Parses PDF and DOCX resumes (`pdfplumber`, `python-docx`), computes a transparent 0–100 ATS score across 4 rubrics, detects role skill gaps, rewrites weak bullets, and writes extracted skills to the Student Profile.
5. **Career Recommendation Engine:** Ranks 32 curated careers using TF-IDF cosine similarity + skill overlap + CGPA alignment, letting students lock a Target Career.
6. **Personalized Learning Path Generator:** Produces a structured week-by-week roadmap (topics, mini-projects, free resources, hours) via Gemini JSON output with interactive progress checkboxes.
7. **AI Interview Preparation Assistant:** Conducts adaptive Technical, HR, and Behavioral mock interviews one question at a time, scoring Clarity, Correctness, and Depth and updating the **Career Readiness Score**.
