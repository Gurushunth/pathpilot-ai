import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models import StudentProfile
from app.schemas import CareerRecommendation

CAREERS_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "careers.json"


class CareerRecommendationService:
    def __init__(self) -> None:
        self._careers = None
        self._vectorizer = None
        self._matrix = None

    def _ensure_loaded(self) -> None:
        if self._careers is not None:
            return
        with CAREERS_PATH.open("r", encoding="utf-8") as f:
            self._careers = json.load(f)
        docs = [
            f"{c['title']} {c['category']} {' '.join(c['required_skills'])} {' '.join(c.get('preferred_skills', []))} {c['description']}"
            for c in self._careers
        ]
        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self._matrix = self._vectorizer.fit_transform(docs)

    def list_all_titles(self) -> list[dict]:
        self._ensure_loaded()
        return [
            {
                "id": c["id"],
                "title": c["title"],
                "category": c["category"],
                "salary_range": c["salary_range"],
                "growth_outlook": c["growth_outlook"],
            }
            for c in self._careers
        ]

    def recommend(self, profile: StudentProfile, top_k: int = 12) -> list[CareerRecommendation]:
        self._ensure_loaded()
        skills = [s.strip() for s in (profile.skills or []) if s.strip()]
        interests = [i.strip() for i in (profile.interests or []) if i.strip()]
        student_query = " ".join(skills + interests + [profile.department or ""])
        if not student_query.strip():
            student_query = "Python SQL Software Engineering Data"

        q_vec = self._vectorizer.transform([student_query])
        tfidf_sims = cosine_similarity(q_vec, self._matrix)[0]

        student_skills_lower = {s.lower() for s in skills}
        student_interests_lower = {i.lower() for i in interests}

        scored: list[CareerRecommendation] = []
        for idx, c in enumerate(self._careers):
            req = c.get("required_skills", [])
            pref = c.get("preferred_skills", [])
            matched = [s for s in req if s.lower() in student_skills_lower]
            gaps = [s for s in req if s.lower() not in student_skills_lower]
            pref_matched = [s for s in pref if s.lower() in student_skills_lower]

            skill_overlap = (len(matched) + 0.4 * len(pref_matched)) / max(len(req), 1)
            skill_overlap = min(skill_overlap, 1.0)
            tfidf_score = float(tfidf_sims[idx])

            gpa_bonus = 1.0 if profile.cgpa >= c.get("min_gpa", 6.0) else max(0.4, profile.cgpa / max(c.get("min_gpa", 6.0), 1.0))

            # Weighted match percentage (0-99)
            raw_match = (0.52 * skill_overlap + 0.35 * min(tfidf_score * 2.2, 1.0) + 0.13 * gpa_bonus) * 100.0
            match_pct = round(min(max(raw_match, 18.0), 98.5), 1)

            # Construct "why it fits" explanation
            reasons = []
            if matched:
                reasons.append(f"Matches {len(matched)}/{len(req)} core skills ({', '.join(matched[:4])})")
            interest_hits = [
                intr for intr in interests
                if intr.lower() in c["title"].lower()
                or intr.lower() in c["category"].lower()
                or intr.lower() in c["description"].lower()
            ]
            if interest_hits:
                reasons.append(f"aligns with your interest in {', '.join(interest_hits[:2])}")
            if profile.cgpa >= c.get("min_gpa", 6.0):
                reasons.append(f"your CGPA ({profile.cgpa:.1f}) meets the {c['min_gpa']} benchmark")
            else:
                reasons.append(f"strong upside if you raise CGPA toward {c['min_gpa']}")
            why_it_fits = "; ".join(reasons) + "."

            scored.append(
                CareerRecommendation(
                    id=c["id"],
                    title=c["title"],
                    category=c["category"],
                    match_pct=match_pct,
                    salary_range=c["salary_range"],
                    growth_outlook=c["growth_outlook"],
                    description=c["description"],
                    required_skills=req,
                    matched_skills=matched,
                    skill_gaps=gaps,
                    why_it_fits=why_it_fits[0].upper() + why_it_fits[1:],
                    is_target=(profile.target_career or "").lower() == c["title"].lower(),
                )
            )

        scored.sort(key=lambda item: item.match_pct, reverse=True)
        return scored[:top_k]


career_service = CareerRecommendationService()
