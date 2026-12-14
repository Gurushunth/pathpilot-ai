import csv
import io
from collections import Counter
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_password_hash, require_admin
from app.database import get_db
from app.models import AdvisorNudge, Course, Enrollment, PlacementDrive, StudentProfile, User
from app.routers.students import serialize_profile
from app.services.readiness_service import compute_readiness
from app.schemas import (
    CourseCreate,
    CourseOut,
    EnrollmentCreate,
    EnrollmentOut,
    EnrollmentUpdate,
    NudgeCreate,
    NudgeOut,
    PlacementDriveCreate,
    PlacementDriveOut,
    StudentCreateAdmin,
    StudentProfileOut,
)

router = APIRouter(prefix="/api/management", tags=["Smart Student Management"])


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


@router.get("/overview")
def management_overview(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    students = db.query(StudentProfile).all()
    courses = db.query(Course).all()
    enrollments = db.query(Enrollment).all()

    total_students = len(students)
    avg_cgpa = round(sum(s.cgpa for s in students) / total_students, 2) if total_students else 0.0
    avg_att = round(sum(s.attendance_pct for s in students) / total_students, 1) if total_students else 0.0
    at_risk_count = sum(1 for s in students if s.at_risk or s.attendance_pct < 70.0)

    dept_counts = Counter(s.department for s in students)
    dept_chart = [{"department": k, "students": v} for k, v in dept_counts.items()]

    grade_counts = Counter(e.grade for e in enrollments)
    grade_order = ["A+", "A", "B", "C", "D", "F"]
    grade_chart = [{"grade": g, "count": grade_counts.get(g, 0)} for g in grade_order]

    att_buckets = [
        {"range": "<65%", "count": sum(1 for s in students if s.attendance_pct < 65)},
        {"range": "65-75%", "count": sum(1 for s in students if 65 <= s.attendance_pct < 75)},
        {"range": "75-85%", "count": sum(1 for s in students if 75 <= s.attendance_pct < 85)},
        {"range": "85-100%", "count": sum(1 for s in students if s.attendance_pct >= 85)},
    ]

    return {
        "total_students": total_students,
        "total_courses": len(courses),
        "total_enrollments": len(enrollments),
        "avg_cgpa": avg_cgpa,
        "avg_attendance_pct": avg_att,
        "at_risk_count": at_risk_count,
        "department_chart": dept_chart,
        "grade_chart": grade_chart,
        "attendance_chart": att_buckets,
    }


@router.get("/students", response_model=list[StudentProfileOut])
def list_students(
    department: Optional[str] = None,
    semester: Optional[int] = None,
    search: Optional[str] = None,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    q = db.query(StudentProfile).join(User)
    if department and department != "All":
        q = q.filter(StudentProfile.department == department)
    if semester:
        q = q.filter(StudentProfile.semester == semester)
    rows = q.order_by(StudentProfile.id.asc()).all()
    if search:
        s_low = search.strip().lower()
        rows = [
            r
            for r in rows
            if s_low in r.user.full_name.lower()
            or s_low in r.roll_number.lower()
            or s_low in r.user.email.lower()
        ]
    return [serialize_profile(r, db) for r in rows]


@router.post("/students", response_model=StudentProfileOut, status_code=201)
def create_student(
    payload: StudentCreateAdmin,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    if db.query(StudentProfile).filter(StudentProfile.roll_number == payload.roll_number).first():
        raise HTTPException(status_code=400, detail="Roll number already exists")

    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        hashed_password=get_password_hash(payload.password),
        role="student",
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        roll_number=payload.roll_number.strip(),
        department=payload.department.strip(),
        semester=payload.semester,
        cgpa=payload.cgpa,
        attendance_pct=payload.attendance_pct,
        internal_marks=payload.internal_marks,
        assignment_scores=payload.assignment_scores,
        study_hours=payload.study_hours,
        participation_score=payload.participation_score,
        skills=["Python", "SQL"],
        interests=[payload.department],
        at_risk=payload.attendance_pct < 68.0 or payload.internal_marks < 55.0,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return serialize_profile(profile, db)


@router.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.id == student_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Student not found")
    user = profile.user
    db.delete(user)
    db.commit()
    return {"deleted": True, "student_id": student_id}


@router.get("/courses", response_model=list[CourseOut])
def list_courses(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(Course).order_by(Course.code.asc()).all()


@router.post("/courses", response_model=CourseOut, status_code=201)
def create_course(
    payload: CourseCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if db.query(Course).filter(Course.code == payload.code.strip().upper()).first():
        raise HTTPException(status_code=400, detail="Course code already exists")
    course = Course(
        code=payload.code.strip().upper(),
        name=payload.name.strip(),
        department=payload.department.strip(),
        semester=payload.semester,
        credits=payload.credits,
        instructor=payload.instructor.strip(),
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.delete("/courses/{course_id}")
def delete_course(
    course_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    db.delete(course)
    db.commit()
    return {"deleted": True}


@router.post("/enrollments", response_model=EnrollmentOut, status_code=201)
def create_enrollment(
    payload: EnrollmentCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    student = db.query(StudentProfile).filter(StudentProfile.id == payload.student_id).first()
    course = db.query(Course).filter(Course.id == payload.course_id).first()
    if not student or not course:
        raise HTTPException(status_code=404, detail="Student or course not found")

    existing = (
        db.query(Enrollment)
        .filter(Enrollment.student_id == payload.student_id, Enrollment.course_id == payload.course_id)
        .first()
    )
    if existing:
        existing.marks = payload.marks
        existing.attendance_pct = payload.attendance_pct
        existing.grade = _marks_to_grade(payload.marks)
        db.commit()
        db.refresh(existing)
        return EnrollmentOut(
            id=existing.id,
            course_id=course.id,
            course_code=course.code,
            course_name=course.name,
            credits=course.credits,
            marks=existing.marks,
            attendance_pct=existing.attendance_pct,
            grade=existing.grade,
        )

    enr = Enrollment(
        student_id=payload.student_id,
        course_id=payload.course_id,
        marks=payload.marks,
        attendance_pct=payload.attendance_pct,
        grade=_marks_to_grade(payload.marks),
    )
    db.add(enr)
    db.commit()
    db.refresh(enr)
    return EnrollmentOut(
        id=enr.id,
        course_id=course.id,
        course_code=course.code,
        course_name=course.name,
        credits=course.credits,
        marks=enr.marks,
        attendance_pct=enr.attendance_pct,
        grade=enr.grade,
    )


@router.patch("/enrollments/{enrollment_id}", response_model=EnrollmentOut)
def update_enrollment(
    enrollment_id: int,
    payload: EnrollmentUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    enr = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enr:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    if payload.marks is not None:
        enr.marks = payload.marks
        enr.grade = _marks_to_grade(payload.marks)
    if payload.attendance_pct is not None:
        enr.attendance_pct = payload.attendance_pct
    db.commit()
    db.refresh(enr)
    return EnrollmentOut(
        id=enr.id,
        course_id=enr.course_id,
        course_code=enr.course.code,
        course_name=enr.course.name,
        credits=enr.course.credits,
        marks=enr.marks,
        attendance_pct=enr.attendance_pct,
        grade=enr.grade,
    )


@router.get("/csv-template")
def download_csv_template():
    content = (
        "full_name,email,roll_number,department,semester,cgpa,attendance_pct,internal_marks,assignment_scores,study_hours,participation_score\n"
        "Rohan Verma,rohan.verma@svcitm.edu.in,SVC26-201,Computer Science,6,8.4,91,86,88,16,8.5\n"
        "Meera Iyer,meera.iyer@svcitm.edu.in,SVC26-202,AI & Data Science,4,6.4,62,54,58,7,5.0\n"
    )
    return PlainTextResponse(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=students_template.csv"},
    )


@router.post("/import-csv")
async def import_students_csv(
    file: UploadFile = File(...),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="CSV file is empty.")
    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = raw.decode("latin-1", errors="ignore")

    reader = csv.DictReader(io.StringIO(decoded))
    required_cols = {"full_name", "email", "roll_number", "department"}
    if not reader.fieldnames or not required_cols.issubset(set(reader.fieldnames)):
        raise HTTPException(
            status_code=400,
            detail=f"CSV must contain columns: {', '.join(sorted(required_cols))}",
        )

    created = 0
    updated = 0
    errors: list[str] = []

    for idx, row in enumerate(reader, start=2):
        try:
            email = (row.get("email") or "").strip().lower()
            roll = (row.get("roll_number") or "").strip()
            name = (row.get("full_name") or "").strip()
            dept = (row.get("department") or "Computer Science").strip()
            if not email or not roll or not name:
                errors.append(f"Row {idx}: missing name/email/roll_number")
                continue

            semester = int(float(row.get("semester") or 6))
            cgpa = float(row.get("cgpa") or 7.5)
            att = float(row.get("attendance_pct") or 80.0)
            internal = float(row.get("internal_marks") or 74.0)
            assign = float(row.get("assignment_scores") or 76.0)
            hours = float(row.get("study_hours") or 12.0)
            part = float(row.get("participation_score") or 7.0)

            existing_user = db.query(User).filter(User.email == email).first()
            if existing_user and existing_user.student_profile:
                prof = existing_user.student_profile
                existing_user.full_name = name
                prof.department = dept
                prof.semester = semester
                prof.cgpa = cgpa
                prof.attendance_pct = att
                prof.internal_marks = internal
                prof.assignment_scores = assign
                prof.study_hours = hours
                prof.participation_score = part
                prof.at_risk = att < 68.0 or internal < 55.0
                updated += 1
            else:
                user = User(
                    email=email,
                    full_name=name,
                    hashed_password=get_password_hash("student123"),
                    role="student",
                )
                db.add(user)
                db.flush()
                prof = StudentProfile(
                    user_id=user.id,
                    roll_number=roll,
                    department=dept,
                    semester=semester,
                    cgpa=cgpa,
                    attendance_pct=att,
                    internal_marks=internal,
                    assignment_scores=assign,
                    study_hours=hours,
                    participation_score=part,
                    skills=["Python", "SQL"],
                    interests=[dept],
                    at_risk=att < 68.0 or internal < 55.0,
                )
                db.add(prof)
                created += 1
        except Exception as exc:
            errors.append(f"Row {idx}: {exc}")

    db.commit()
    return {
        "created": created,
        "updated": updated,
        "errors": errors[:10],
    }


@router.post("/nudge", response_model=NudgeOut, status_code=201)
def send_advisor_nudge(
    payload: NudgeCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    student = db.query(StudentProfile).filter(StudentProfile.id == payload.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    nudge = AdvisorNudge(
        student_id=student.id,
        message=payload.message.strip(),
        sender_name=current_user.full_name,
    )
    db.add(nudge)
    db.commit()
    db.refresh(nudge)
    return nudge


def _serialize_drive(drive: PlacementDrive, students: list[StudentProfile], db: Session) -> PlacementDriveOut:
    req_lower = [s.lower() for s in (drive.required_skills or [])]
    eligible: list[str] = []
    for st in students:
        st_skills = {s.lower() for s in (st.skills or [])}
        skills_ok = (
            sum(1 for r in req_lower if r in st_skills) >= max(1, len(req_lower) // 2)
            if req_lower
            else True
        )
        readiness = compute_readiness(st, db).overall_score
        if st.cgpa >= drive.min_cgpa and readiness >= drive.min_readiness and skills_ok:
            eligible.append(f"{st.user.full_name} ({st.roll_number})")

    return PlacementDriveOut(
        id=drive.id,
        company=drive.company,
        role=drive.role,
        min_cgpa=drive.min_cgpa,
        min_readiness=drive.min_readiness,
        required_skills=drive.required_skills or [],
        package_lpa=drive.package_lpa,
        eligible_count=len(eligible),
        eligible_students=eligible,
        created_at=drive.created_at,
    )


@router.get("/drives", response_model=list[PlacementDriveOut])
def list_placement_drives(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    drives = db.query(PlacementDrive).order_by(PlacementDrive.created_at.desc()).all()
    students = db.query(StudentProfile).all()
    return [_serialize_drive(d, students, db) for d in drives]


@router.post("/drives", response_model=PlacementDriveOut, status_code=201)
def create_placement_drive(
    payload: PlacementDriveCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    drive = PlacementDrive(
        company=payload.company.strip(),
        role=payload.role.strip(),
        min_cgpa=payload.min_cgpa,
        min_readiness=payload.min_readiness,
        required_skills=[s.strip() for s in payload.required_skills if s.strip()],
        package_lpa=payload.package_lpa.strip(),
    )
    db.add(drive)
    db.commit()
    db.refresh(drive)
    students = db.query(StudentProfile).all()
    return _serialize_drive(drive, students, db)
