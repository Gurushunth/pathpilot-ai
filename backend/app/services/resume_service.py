import io
import json
import re
from pathlib import Path

import docx
import pdfplumber
from fastapi import HTTPException, UploadFile
from pydantic import BaseModel

from app.schemas import ATSBreakdown, BulletRewrite, ResumeAnalysisResponse
from app.services.gemini_service import gemini_service

CAREERS_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "careers.json"

KNOWN_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#", "Go", "Rust",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite",
    "React", "Next.js", "Node.js", "Express", "FastAPI", "Django", "Flask", "Spring Boot",
    "HTML", "CSS", "Tailwind CSS", "Figma", "Wireframing", "Prototyping",
    "Machine Learning", "Deep Learning", "Scikit-Learn", "PyTorch", "TensorFlow",
    "Pandas", "NumPy", "OpenCV", "NLP", "LLMs", "RAG", "LangChain", "Transformers",
    "Data Visualization", "Power BI", "Tableau", "Excel", "Statistics", "A/B Testing",
    "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Terraform", "CI/CD", "Linux", "Git",
    "REST API", "GraphQL", "Microservices", "System Design", "Spark", "Airflow", "Kafka",
    "Networking", "Cybersecurity", "OWASP", "SIEM", "Penetration Testing",
    "Kotlin", "Flutter", "Dart", "Swift", "Unity", "Unreal Engine", "ROS2", "Verilog",
    "Agile", "Communication", "Leadership", "Problem Solving", "Testing", "Pytest",
]


class _ResumeLLMOutput(BaseModel):
    skills: list[str]
    education: list[str]
    projects: list[str]
    experience: list[str]
    bullet_rewrites: list[BulletRewrite]
    summary_feedback: str


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    lower = (filename or "").lower()
    if lower.endswith(".pdf"):
        try:
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                pages = [page.extract_text() or "" for page in pdf.pages]
            text = "\n".join(pages).strip()
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Could not read PDF file (it may be corrupted or encrypted): {exc}",
            ) from exc
    elif lower.endswith(".docx"):
        try:
            document = docx.Document(io.BytesIO(content))
            parts = [p.text for p in document.paragraphs if p.text.strip()]
            for table in document.tables:
                for row in table.rows:
                    row_txt = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_txt:
                        parts.append(row_txt)
            text = "\n".join(parts).strip()
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Could not read DOCX file: {exc}",
            ) from exc
    elif lower.endswith(".txt"):
        text = content.decode("utf-8", errors="ignore").strip()
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Please upload a PDF, DOCX, or TXT resume.",
        )

    if len(text) < 40:
        raise HTTPException(
            status_code=400,
            detail="Extracted resume text is too short or unreadable (possibly a scanned image PDF without text layer).",
        )
    return text


def _load_target_role_skills(target_role: str) -> list[str]:
    with CAREERS_PATH.open("r", encoding="utf-8") as f:
        careers = json.load(f)
    role_lower = target_role.strip().lower()
    for c in careers:
        if c["title"].lower() == role_lower or role_lower in c["title"].lower():
            return list(dict.fromkeys(c.get("required_skills", []) + c.get("preferred_skills", [])))
    return ["Python", "SQL", "Git", "REST API", "Problem Solving", "Communication"]


def _extract_skills_deterministic(text: str) -> list[str]:
    found: list[str] = []
    text_lower = text.lower()
    for skill in KNOWN_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def _extract_section_lines(text: str, section_headers: tuple[str, ...]) -> list[str]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    results: list[str] = []
    capturing = False
    stop_headers = (
        "education", "skills", "technical skills", "projects", "experience",
        "work experience", "internships", "certifications", "achievements", "summary",
    )
    for ln in lines:
        low = ln.lower().rstrip(":")
        if any(low == h or low.startswith(h + " ") for h in section_headers) and len(ln) < 45:
            capturing = True
            continue
        if capturing and any(low == sh or low.startswith(sh + ":") for sh in stop_headers) and len(ln) < 45:
            capturing = False
            continue
        if capturing:
            results.append(ln.lstrip("•-* ").strip())
            if len(results) >= 6:
                break
    return results


def _compute_ats_score(
    text: str, extracted_skills: list[str], target_skills: list[str]
) -> tuple[float, ATSBreakdown, list[str], list[str]]:
    lower = text.lower()
    extracted_lower = {s.lower() for s in extracted_skills}

    matched = [s for s in target_skills if s.lower() in extracted_lower]
    missing = [s for s in target_skills if s.lower() not in extracted_lower]

    # 1. Keywords (0-30)
    if target_skills:
        role_ratio = len(matched) / max(len(target_skills), 1)
    else:
        role_ratio = 0.5
    breadth_bonus = min(len(extracted_skills) / 12.0, 1.0)
    keywords_score = round(min(30.0, 30.0 * (0.65 * role_ratio + 0.35 * breadth_bonus)), 1)

    # 2. Formatting (0-20)
    word_count = len(text.split())
    has_email = bool(re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text))
    has_phone = bool(re.search(r"(\+?\d[\d\s\-]{7,15}\d)", text))
    has_bullets = bool(re.search(r"(^|\n)\s*[•\-*]", text))
    fmt = 6.0
    if 180 <= word_count <= 950:
        fmt += 6.0
    elif word_count >= 100:
        fmt += 3.0
    if has_email:
        fmt += 3.0
    if has_phone:
        fmt += 2.0
    if has_bullets:
        fmt += 3.0
    formatting_score = round(min(20.0, fmt), 1)

    # 3. Sections (0-25)
    section_checks = [
        ("education", ["education", "b.tech", "bachelor", "university", "cgpa"]),
        ("skills", ["skills", "technologies", "tech stack", "languages"]),
        ("projects", ["projects", "built", "developed", "github"]),
        ("experience", ["experience", "internship", "intern", "worked", "engineer"]),
        ("summary", ["summary", "objective", "profile", "achievements"]),
    ]
    sec_hits = sum(1 for _, kws in section_checks if any(k in lower for k in kws))
    sections_score = round(min(25.0, sec_hits * 5.0), 1)

    # 4. Quantified Achievements (0-25)
    quant_matches = re.findall(
        r"\b\d+(?:\.\d+)?%|\b\d+\+|\$\d+|\b\d+x\b|\b\d{2,}\s*(?:users|ms|requests|rows|students|hours|models|apis)",
        lower,
    )
    action_verbs = [
        "built", "designed", "engineered", "improved", "reduced", "increased",
        "automated", "deployed", "trained", "architected", "led", "implemented", "optimized",
    ]
    verb_hits = sum(1 for v in action_verbs if re.search(rf"\b{v}\b", lower))
    quant_score = round(min(25.0, min(len(quant_matches), 5) * 3.5 + min(verb_hits, 5) * 1.5), 1)

    total = round(min(100.0, keywords_score + formatting_score + sections_score + quant_score), 1)
    breakdown = ATSBreakdown(
        keywords=keywords_score,
        formatting=formatting_score,
        sections=sections_score,
        quantified_achievements=quant_score,
    )
    return total, breakdown, matched, missing


class ResumeAnalyzerService:
    async def analyze_upload(
        self, file: UploadFile, target_role: str, job_description: str = ""
    ) -> ResumeAnalysisResponse:
        content = await file.read()
        return self.analyze_bytes(
            filename=file.filename or "resume.pdf",
            content=content,
            target_role=target_role,
            job_description=job_description,
        )

    def analyze_bytes(
        self,
        filename: str,
        content: bytes,
        target_role: str,
        job_description: str = "",
    ) -> ResumeAnalysisResponse:
        text = extract_text_from_bytes(filename, content)
        role = (target_role or "AI / Machine Learning Engineer").strip()
        target_skills = _load_target_role_skills(role)

        det_skills = _extract_skills_deterministic(text)
        det_edu = _extract_section_lines(text, ("education", "academic"))
        det_proj = _extract_section_lines(text, ("projects", "key projects"))
        det_exp = _extract_section_lines(text, ("experience", "work experience", "internships"))

        # Find candidate weak bullets
        raw_lines = [
            ln.strip().lstrip("•-* ").strip()
            for ln in text.splitlines()
            if len(ln.strip()) > 20 and (ln.strip().startswith(("•", "-", "*")) or "worked" in ln.lower() or "made" in ln.lower() or "helped" in ln.lower())
        ]

        prompt = gemini_service.load_prompt(
            "resume",
            target_role=role,
            resume_text=text[:6000],
        )

        def fallback_fn() -> dict:
            rewrites = []
            candidates = raw_lines[:3] if raw_lines else [
                "Worked on a web application project for college students",
                "Used Python to analyze data and make charts",
            ]
            for orig in candidates[:3]:
                rewrites.append(
                    {
                        "original": orig,
                        "improved": (
                            f"Engineered and deployed {orig.lower().rstrip('.')} using {det_skills[0] if det_skills else 'modern tooling'}, "
                            "improving workflow efficiency by 30% and reducing manual effort."
                        ),
                        "reason": "Replaces passive phrasing with a strong action verb, specific stack, and measurable impact.",
                    }
                )
            return {
                "skills": det_skills or ["Python", "SQL", "Git"],
                "education": det_edu or ["Bachelor's degree details detected in resume"],
                "projects": det_proj or ["Project entries detected in resume"],
                "experience": det_exp or ["Internship / academic project experience"],
                "bullet_rewrites": rewrites,
                "summary_feedback": (
                    f"Your resume covers {len(det_skills)} recognized technical skills for {role}. "
                    "Add quantified metrics (latency, accuracy, users served) and explicitly mirror missing target-role keywords to boost ATS ranking."
                ),
            }

        llm_out, llm_used = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_ResumeLLMOutput,
            fallback_fn=fallback_fn,
        )

        merged_skills = list(dict.fromkeys(det_skills + [s.strip() for s in llm_out.skills if s.strip()]))
        ats_score, breakdown, matched, missing = _compute_ats_score(
            text=text, extracted_skills=merged_skills, target_skills=target_skills
        )

        jd_match_pct = None
        jd_missing_skills: list[str] = []
        jd_clean = (job_description or "").strip()
        if len(jd_clean) >= 20:
            jd_skills = _extract_skills_deterministic(jd_clean)
            if jd_skills:
                merged_lower = {s.lower() for s in merged_skills}
                jd_matched = [s for s in jd_skills if s.lower() in merged_lower]
                jd_missing_skills = [s for s in jd_skills if s.lower() not in merged_lower]
                jd_match_pct = round((len(jd_matched) / len(jd_skills)) * 100.0, 1)
            else:
                # Fallback token overlap if JD has no exact skill dictionary hits
                jd_words = {w.lower() for w in re.findall(r"[a-zA-Z]{4,}", jd_clean)}
                res_words = {w.lower() for w in re.findall(r"[a-zA-Z]{4,}", text)}
                if jd_words:
                    jd_match_pct = round(min(100.0, (len(jd_words & res_words) / len(jd_words)) * 140.0), 1)

        return ResumeAnalysisResponse(
            filename=filename,
            ats_score=ats_score,
            breakdown=breakdown,
            target_role=role,
            extracted_skills=merged_skills,
            matched_skills=matched,
            missing_skills=missing,
            education=llm_out.education or det_edu,
            projects=llm_out.projects or det_proj,
            experience=llm_out.experience or det_exp,
            bullet_rewrites=llm_out.bullet_rewrites[:3],
            summary_feedback=llm_out.summary_feedback,
            jd_match_pct=jd_match_pct,
            jd_missing_skills=jd_missing_skills,
            saved_to_profile=False,
            llm_used=llm_used,
        )


resume_service = ResumeAnalyzerService()
