from pathlib import Path
import sys

# Ensure backend root is importable when run directly
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy.orm import Session

from app.auth import get_password_hash
from app.database import Base, SessionLocal, engine
from app.models import (
    AdmissionLead,
    AdvisorNudge,
    Course,
    Enrollment,
    InterviewSession,
    LearningPath,
    PlacementDrive,
    StudentProfile,
    User,
)


def _marks_to_grade(marks: float) -> str:
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    if marks >= 50:
        return "D"
    return "F"


def seed_database(db: Session) -> None:
    ml_model_file = BACKEND_DIR / "ml" / "performance_model.joblib"
    if not ml_model_file.exists():
        from ml.train_model import train_and_save

        train_and_save()

    if db.query(User).count() > 0:
        return

    # 1. Admin User
    admin_user = User(
        email="admin@pathpilot.edu",
        full_name="Dr. Kavitha Rao (Dean & Admin)",
        hashed_password=get_password_hash("admin123"),
        role="admin",
    )
    db.add(admin_user)

    # 2. Courses
    courses_data = [
        ("CS601", "Machine Learning & Pattern Recognition", "Computer Science", 6, 4, "Dr. Arvind Menon"),
        ("CS602", "Full-Stack Web Engineering", "Computer Science", 6, 4, "Prof. Sneha Kulkarni"),
        ("CS603", "Database Management & SQL Systems", "Computer Science", 6, 4, "Dr. Rajeshwari N"),
        ("AI604", "Deep Learning & Neural Networks", "AI & Data Science", 6, 4, "Dr. Vikramaditya S"),
        ("AI605", "Natural Language Processing & LLMs", "AI & Data Science", 6, 3, "Prof. Ananya Deshmukh"),
        ("EC501", "Embedded Systems & IoT Architecture", "Electronics & Comm.", 5, 4, "Dr. Karthik Hegde"),
        ("EC502", "VLSI Digital Design", "Electronics & Comm.", 5, 4, "Prof. Deepa Nair"),
        ("ME401", "Robotics & Kinematics", "Mechanical & Robotics", 4, 4, "Dr. Suresh Babu"),
    ]
    courses = []
    for code, name, dept, sem, cr, inst in courses_data:
        c = Course(code=code, name=name, department=dept, semester=sem, credits=cr, instructor=inst)
        db.add(c)
        courses.append(c)
    db.flush()

    # 3. Demo Students (16 realistic profiles across departments)
    students_seed = [
        {
            "email": "aarav@pathpilot.edu",
            "name": "Aarav Sharma",
            "roll": "SVC26-101",
            "dept": "Computer Science",
            "sem": 6,
            "cgpa": 8.4,
            "att": 89.0,
            "internal": 84.0,
            "assign": 87.0,
            "hours": 16.5,
            "part": 8.5,
            "skills": ["Python", "SQL", "Pandas", "React", "Git", "REST API"],
            "interests": ["Artificial Intelligence", "Machine Learning", "Backend Systems"],
            "target": "AI / Machine Learning Engineer",
            "pred": "A",
            "risk": False,
            "resume_score": 76.0,
            "resume_file": "aarav_sharma_resume.pdf",
            "interview_avg": 78.5,
        },
        {
            "email": "priya@pathpilot.edu",
            "name": "Priya Nair",
            "roll": "SVC26-102",
            "dept": "AI & Data Science",
            "sem": 6,
            "cgpa": 9.1,
            "att": 94.0,
            "internal": 91.0,
            "assign": 93.0,
            "hours": 21.0,
            "part": 9.2,
            "skills": ["Python", "PyTorch", "Scikit-Learn", "SQL", "NLP", "LLMs", "Docker"],
            "interests": ["Generative AI", "Research", "Data Science"],
            "target": "Generative AI & NLP Engineer",
            "pred": "A+",
            "risk": False,
            "resume_score": 88.0,
            "resume_file": "priya_nair_cv.pdf",
            "interview_avg": 86.0,
        },
        {
            "email": "dev@pathpilot.edu",
            "name": "Devendra Patel",
            "roll": "SVC26-103",
            "dept": "Computer Science",
            "sem": 6,
            "cgpa": 6.1,
            "att": 61.0,
            "internal": 51.0,
            "assign": 54.0,
            "hours": 6.0,
            "part": 4.5,
            "skills": ["HTML", "CSS", "JavaScript"],
            "interests": ["Web Development"],
            "target": "Frontend & UI Engineer",
            "pred": "D",
            "risk": True,
            "resume_score": 52.0,
            "resume_file": None,
            "interview_avg": None,
        },
        ("rohan@pathpilot.edu", "Rohan Kulkarni", "SVC26-104", "Computer Science", 6, 7.8, 84.0, 78.0, 81.0, 14.0, 7.6, ["Java", "Spring Boot", "SQL", "Docker", "Git"], ["Backend Engineering", "Cloud"], "Backend & Distributed Systems Engineer", "B", False),
        ("ananya@pathpilot.edu", "Ananya Iyer", "SVC26-105", "AI & Data Science", 6, 8.7, 91.0, 86.0, 89.0, 18.0, 8.8, ["Python", "SQL", "Pandas", "Power BI", "Statistics", "Scikit-Learn"], ["Data Analytics", "FinTech"], "Data Scientist", "A", False),
        ("kabir@pathpilot.edu", "Kabir Mehta", "SVC26-106", "Computer Science", 4, 7.2, 76.0, 72.0, 74.0, 12.0, 7.0, ["JavaScript", "TypeScript", "React", "Next.js", "Tailwind CSS"], ["UI Engineering", "Product Design"], "Full-Stack Software Engineer", "B", False),
        ("sneha@pathpilot.edu", "Sneha Reddy", "SVC26-107", "Electronics & Comm.", 5, 8.1, 88.0, 81.0, 83.0, 15.0, 8.0, ["C", "C++", "Verilog", "Digital Logic", "Python"], ["Semiconductors", "Hardware"], "VLSI & RTL Design Engineer", "A", False),
        ("vikram@pathpilot.edu", "Vikram Joshi", "SVC26-108", "Electronics & Comm.", 5, 6.3, 64.0, 56.0, 59.0, 7.0, 5.2, ["C", "Microcontrollers", "Sensors"], ["IoT", "Embedded"], "Embedded Systems & Firmware Engineer", "C", True),
        ("diya@pathpilot.edu", "Diya Chatterjee", "SVC26-109", "AI & Data Science", 6, 8.9, 92.0, 88.0, 90.0, 19.0, 9.0, ["Python", "TensorFlow", "OpenCV", "PyTorch", "Linear Algebra"], ["Computer Vision", "Robotics"], "Computer Vision Engineer", "A+", False),
        ("arjun@pathpilot.edu", "Arjun Verma", "SVC26-110", "Computer Science", 6, 7.6, 81.0, 75.0, 77.0, 13.5, 7.4, ["Linux", "Docker", "AWS", "Terraform", "CI/CD", "Git"], ["Cloud Infrastructure", "DevOps"], "Cloud & DevOps Engineer", "B", False),
        ("isha@pathpilot.edu", "Isha Gupta", "SVC26-111", "Computer Science", 4, 8.0, 86.0, 80.0, 82.0, 15.0, 8.1, ["Python", "Networking", "Linux", "OWASP", "SQL"], ["Cybersecurity"], "Cybersecurity Analyst", "A", False),
        ("manav@pathpilot.edu", "Manav Singh", "SVC26-112", "Mechanical & Robotics", 4, 7.5, 79.0, 73.0, 76.0, 13.0, 7.3, ["C++", "Python", "ROS2", "Control Systems"], ["Robotics"], "Robotics & Autonomous Systems Engineer", "B", False),
        ("tanya@pathpilot.edu", "Tanya Bansal", "SVC26-113", "AI & Data Science", 4, 6.0, 58.0, 49.0, 52.0, 5.5, 4.2, ["Python", "Excel", "SQL"], ["Data Analysis"], "Business & Data Analyst", "D", True),
        ("nikhil@pathpilot.edu", "Nikhil Das", "SVC26-114", "Computer Science", 6, 8.3, 87.0, 82.0, 84.0, 16.0, 8.2, ["Kotlin", "Flutter", "Dart", "REST API", "Git"], ["Mobile Apps"], "Mobile App Developer (Android / Flutter)", "A", False),
        ("riya@pathpilot.edu", "Riya Kapoor", "SVC26-115", "Computer Science", 6, 7.9, 83.0, 77.0, 79.0, 14.5, 7.9, ["Figma", "User Research", "Wireframing", "HTML", "CSS"], ["UX Design", "Product Management"], "UI/UX Product Designer", "B", False),
        ("siddharth@pathpilot.edu", "Siddharth Bose", "SVC26-116", "AI & Data Science", 6, 8.6, 90.0, 85.0, 86.0, 17.5, 8.4, ["Python", "SQL", "Spark", "Airflow", "ETL", "Docker"], ["Data Engineering", "Cloud"], "Data Engineer", "A", False),
    ]

    created_profiles: list[StudentProfile] = []
    for idx, item in enumerate(students_seed):
        if isinstance(item, dict):
            d = item
        else:
            d = {
                "email": item[0], "name": item[1], "roll": item[2], "dept": item[3],
                "sem": item[4], "cgpa": item[5], "att": item[6], "internal": item[7],
                "assign": item[8], "hours": item[9], "part": item[10], "skills": item[11],
                "interests": item[12], "target": item[13], "pred": item[14], "risk": item[15],
                "resume_score": 68.0 if not item[15] else 48.0,
                "resume_file": None,
                "interview_avg": None,
            }

        u = User(
            email=d["email"],
            full_name=d["name"],
            hashed_password=get_password_hash("student123"),
            role="student",
        )
        db.add(u)
        db.flush()

        prof = StudentProfile(
            user_id=u.id,
            roll_number=d["roll"],
            department=d["dept"],
            semester=d["sem"],
            cgpa=d["cgpa"],
            attendance_pct=d["att"],
            internal_marks=d["internal"],
            assignment_scores=d["assign"],
            study_hours=d["hours"],
            participation_score=d["part"],
            skills=d["skills"],
            interests=d["interests"],
            target_career=d["target"],
            resume_filename=d["resume_file"],
            resume_score=d["resume_score"],
            predicted_grade=d["pred"],
            at_risk=d["risk"],
            interview_avg_score=d["interview_avg"],
        )
        db.add(prof)
        db.flush()
        created_profiles.append(prof)

        # Enroll in 3 relevant courses
        for c_offset in range(3):
            course = courses[(idx + c_offset) % len(courses)]
            m = max(38.0, min(98.0, d["internal"] + (c_offset - 1) * 4.0))
            a = max(45.0, min(99.0, d["att"] + (c_offset - 1) * 2.5))
            db.add(
                Enrollment(
                    student_id=prof.id,
                    course_id=course.id,
                    marks=round(m, 1),
                    attendance_pct=round(a, 1),
                    grade=_marks_to_grade(m),
                )
            )

    # 4. Seed starter Learning Path & Interview for primary demo student (Aarav)
    aarav = created_profiles[0]
    aarav_weeks = [
        {
            "week_number": 1,
            "title": "Machine Learning Foundations & Scikit-Learn",
            "topics": ["Supervised vs Unsupervised Learning", "Feature Engineering & Cross-Validation", "Random Forest & Gradient Boosting"],
            "mini_project": "Build an end-to-end student dropout predictor with Scikit-Learn and evaluation metrics.",
            "free_resources": [
                {"title": "Intro to Machine Learning", "platform": "Kaggle Learn", "url": "https://www.kaggle.com/learn/intro-to-machine-learning"},
                {"title": "Scikit-Learn User Guide", "platform": "Scikit-Learn", "url": "https://scikit-learn.org/stable/user_guide.html"},
            ],
            "estimated_hours": 10,
            "completed": True,
        },
        {
            "week_number": 2,
            "title": "Applied Statistics & Experimentation",
            "topics": ["Probability Distributions", "Hypothesis Testing & p-values", "Bias-Variance Tradeoff"],
            "mini_project": "Run A/B test statistical analysis on a synthetic ed-tech conversion dataset.",
            "free_resources": [
                {"title": "StatQuest Statistics Fundamentals", "platform": "StatQuest", "url": "https://statquest.org/"},
                {"title": "Khan Academy Statistics", "platform": "Khan Academy", "url": "https://www.khanacademy.org/math/statistics-probability"},
            ],
            "estimated_hours": 8,
            "completed": True,
        },
        {
            "week_number": 3,
            "title": "Deep Learning with PyTorch",
            "topics": ["Tensors & Autograd", "Neural Network Architectures", "Training Loops & Regularization"],
            "mini_project": "Train a tabular + text classification neural network in PyTorch.",
            "free_resources": [
                {"title": "Learn the Basics of PyTorch", "platform": "PyTorch.org", "url": "https://pytorch.org/tutorials/beginner/basics/intro.html"},
                {"title": "Deep Learning Course", "platform": "fast.ai", "url": "https://course.fast.ai/"},
            ],
            "estimated_hours": 12,
            "completed": False,
        },
        {
            "week_number": 4,
            "title": "TensorFlow & Production Model Serving",
            "topics": ["Keras Sequential & Functional API", "Model Serialization & ONNX", "FastAPI Inference Endpoints"],
            "mini_project": "Serve a trained classifier behind a FastAPI REST microservice.",
            "free_resources": [
                {"title": "TensorFlow Core Tutorials", "platform": "TensorFlow", "url": "https://www.tensorflow.org/tutorials"},
                {"title": "FastAPI Tutorial", "platform": "FastAPI", "url": "https://fastapi.tiangolo.com/tutorial/"},
            ],
            "estimated_hours": 10,
            "completed": False,
        },
    ]
    db.add(
        LearningPath(
            student_id=aarav.id,
            career_title="AI / Machine Learning Engineer",
            skill_gaps=["Machine Learning", "Scikit-Learn", "PyTorch", "TensorFlow", "Statistics", "Deep Learning"],
            weeks_json=aarav_weeks,
            progress_pct=50.0,
            source="seeded",
        )
    )

    db.add(
        InterviewSession(
            student_id=aarav.id,
            target_role="AI / Machine Learning Engineer",
            difficulty="Medium",
            status="completed",
            questions_json=[
                {
                    "index": 0,
                    "category": "Technical",
                    "question": "How do you prevent data leakage when preprocessing features for a scikit-learn model?",
                    "answer": "I fit scalers, imputers, and vectorizers inside a Pipeline only on the training fold and transform validation/test splits separately.",
                    "clarity": 8.2,
                    "correctness": 8.5,
                    "depth": 7.6,
                    "overall": 8.1,
                    "feedback": "Accurate explanation of Pipeline isolation; mention nested CV for hyperparameter tuning too.",
                    "model_answer": "Always wrap preprocessing inside sklearn Pipeline/ColumnTransformer fitted strictly on X_train inside each CV fold.",
                }
            ],
            average_score=78.5,
            summary_json={
                "avg_clarity": 8.2,
                "avg_correctness": 8.5,
                "avg_depth": 7.6,
                "avg_overall_10": 8.1,
                "avg_score_100": 78.5,
                "strengths": ["Clear explanation of ML pipelines and leakage prevention"],
                "weak_areas": ["Deep learning deployment trade-offs and latency optimization"],
                "recommendation": "Continue practicing PyTorch and MLOps scenario questions.",
            },
        )
    )

    # 5. Seed Sample Admission Leads
    leads = [
        AdmissionLead(
            application_ref="SVC-2026-A104F2",
            full_name="Karthik Subramanian",
            email="karthik.sub@example.com",
            phone="+91-9845011223",
            program_interest="B.Tech Artificial Intelligence & Machine Learning",
            qualification="12th Grade PCM (CBSE)",
            score_pct=92.4,
            notes="Interested in Merit Excellence scholarship and AI Lab access.",
            status="Shortlisted",
        ),
        AdmissionLead(
            application_ref="SVC-2026-B892C1",
            full_name="Zoya Khan",
            email="zoya.khan@example.com",
            phone="+91-9900144556",
            program_interest="B.Tech Computer Science & Engineering",
            qualification="12th Grade PCM (ISC)",
            score_pct=88.5,
            notes="Requires on-campus twin AC hostel accommodation.",
            status="Submitted",
        ),
    ]
    for ld in leads:
        db.add(ld)

    # 6. Seed Placement Drives & Sample Advisor Nudge
    db.add(
        PlacementDrive(
            company="NVIDIA India R&D",
            role="AI / Machine Learning Engineer (Intern + PPO)",
            min_cgpa=7.5,
            min_readiness=40.0,
            required_skills=["Python", "SQL", "PyTorch", "Machine Learning"],
            package_lpa="18 - 28 LPA",
        )
    )
    db.add(
        PlacementDrive(
            company="Razorpay",
            role="Full-Stack Software Engineer",
            min_cgpa=7.0,
            min_readiness=35.0,
            required_skills=["React", "TypeScript", "SQL", "REST API"],
            package_lpa="14 - 22 LPA",
        )
    )
    if len(created_profiles) >= 3:
        db.add(
            AdvisorNudge(
                student_id=created_profiles[2].id,
                message="Your attendance is below 65%. Please meet your faculty advisor this week to build a recovery plan.",
                sender_name="Dr. Kavitha Rao (Dean & Admin)",
            )
        )

    db.commit()
    print("Seeded PathPilot AI database with 1 admin, 16 students, 8 courses, and sample leads.")


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        seed_database(session)
    finally:
        session.close()
