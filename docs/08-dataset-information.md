# 8. Dataset Information

PathPilot AI creates and bundles three structured datasets for reproducible training, retrieval, and demo seeding:

### 8.1 Synthetic Student Performance Dataset (`backend/data/student_performance.csv`)
- **Size:** 1,500 synthetic student records generated with `numpy.random.default_rng(seed=42)`.
- **Columns:** `attendance_pct`, `internal_marks`, `assignment_scores`, `study_hours`, `previous_gpa`, `participation_score`, `final_score`, `final_grade`, `final_result`.
- **Class Distribution:** `Pass` = 1,008 (67.2%), `At-Risk` = 256 (17.1%), `Distinction` = 236 (15.7%).

### 8.2 Career Catalog Dataset (`backend/data/careers.json`)
- **Size:** 32 curated careers across Artificial Intelligence & Data, Software Engineering, Cloud & Infrastructure, Cybersecurity, Analytics & Business, Product & Design, and Hardware & Core Engineering.
- **Fields per Career:** `id`, `title`, `category`, `required_skills`, `preferred_skills`, `min_gpa`, `salary_range`, `growth_outlook`, `description`.

### 8.3 Institutional Knowledge Base (`backend/data/college_kb.json`)
- **Institution:** SVC Institute of Technology & Management (SVCITM).
- **Coverage:** 11 structured topic documents covering campus overview, B.Tech/PG programs and tuition fees, eligibility criteria, 2026 deadlines, merit scholarships, hostels & dining, GPU/robotics labs & library, placements, sports/transport, and admissions contact hours, plus 5 suggested questions.

### 8.4 Seeded Operational Database (`backend/scripts/seed.py`)
- Seeds 1 Admin account, 16 diverse Student profiles across 4 departments, 8 Courses, 48 course Enrollments, starter Learning Path & Interview Session for demo student `aarav@pathpilot.edu`, and 2 sample Admission Leads.
