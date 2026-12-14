import json
from pathlib import Path

from pydantic import BaseModel

from app.models import LearningPath, StudentProfile
from app.schemas import LearningPathOut, LearningResource, LearningWeek
from app.services.gemini_service import gemini_service

CAREERS_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "careers.json"


class _LearningWeekLLM(BaseModel):
    week_number: int
    title: str
    topics: list[str]
    mini_project: str
    free_resources: list[LearningResource]
    estimated_hours: int


class _LearningPathLLMOutput(BaseModel):
    weeks: list[_LearningWeekLLM]


def _get_career_entry(career_title: str) -> dict | None:
    with CAREERS_PATH.open("r", encoding="utf-8") as f:
        careers = json.load(f)
    low = career_title.strip().lower()
    for c in careers:
        if c["title"].lower() == low or low in c["title"].lower():
            return c
    return None


RESOURCE_MAP = {
    "python": LearningResource(title="Python Official Tutorial & Practice", platform="Python.org", url="https://docs.python.org/3/tutorial/"),
    "sql": LearningResource(title="SQLBolt Interactive Lessons", platform="SQLBolt", url="https://sqlbolt.com/"),
    "machine learning": LearningResource(title="Intro to Machine Learning", platform="Kaggle Learn", url="https://www.kaggle.com/learn/intro-to-machine-learning"),
    "scikit-learn": LearningResource(title="Scikit-Learn User Guide", platform="Scikit-Learn", url="https://scikit-learn.org/stable/user_guide.html"),
    "pytorch": LearningResource(title="Learn the Basics of PyTorch", platform="PyTorch.org", url="https://pytorch.org/tutorials/beginner/basics/intro.html"),
    "tensorflow": LearningResource(title="TensorFlow Core Tutorials", platform="TensorFlow", url="https://www.tensorflow.org/tutorials"),
    "react": LearningResource(title="React Official Learn Guide", platform="React.dev", url="https://react.dev/learn"),
    "next.js": LearningResource(title="Next.js App Router Foundations", platform="Next.js", url="https://nextjs.org/learn"),
    "typescript": LearningResource(title="TypeScript Handbook", platform="TypeScriptLang", url="https://www.typescriptlang.org/docs/handbook/"),
    "docker": LearningResource(title="Docker Getting Started Workshop", platform="Docker Docs", url="https://docs.docker.com/get-started/"),
    "kubernetes": LearningResource(title="Learn Kubernetes Basics", platform="Kubernetes.io", url="https://kubernetes.io/docs/tutorials/kubernetes-basics/"),
    "fastapi": LearningResource(title="FastAPI Tutorial - User Guide", platform="FastAPI", url="https://fastapi.tiangolo.com/tutorial/"),
    "llms": LearningResource(title="LLM Course & Transformers", platform="Hugging Face", url="https://huggingface.co/learn/nlp-course/"),
    "nlp": LearningResource(title="Hugging Face NLP Course", platform="Hugging Face", url="https://huggingface.co/learn/nlp-course/"),
    "aws": LearningResource(title="AWS Cloud Practitioner Essentials", platform="AWS Skill Builder", url="https://explore.skillbuilder.aws/"),
    "git": LearningResource(title="Pro Git & Interactive Branching", platform="LearnGitBranching", url="https://learngitbranching.js.org/"),
}


class LearningPathService:
    def generate_roadmap(
        self,
        profile: StudentProfile,
        career_title: str,
        weeks_count: int = 6,
    ) -> tuple[list[str], list[LearningWeek], str]:
        career = _get_career_entry(career_title)
        req_skills = career["required_skills"] if career else ["Python", "SQL", "System Design", "Docker", "Git"]
        student_skills = [s.strip() for s in (profile.skills or []) if s.strip()]
        student_lower = {s.lower() for s in student_skills}
        skill_gaps = [s for s in req_skills if s.lower() not in student_lower]
        if not skill_gaps:
            skill_gaps = (career.get("preferred_skills", []) if career else []) or req_skills[:3]

        prompt = gemini_service.load_prompt(
            "learning_path",
            career_title=career_title,
            current_skills=", ".join(student_skills) or "Foundational programming",
            skill_gaps=", ".join(skill_gaps),
            department=profile.department,
            cgpa=profile.cgpa,
            weeks_count=weeks_count,
        )

        def fallback_fn() -> dict:
            weeks = []
            focus_items = skill_gaps + [s for s in req_skills if s not in skill_gaps]
            for w in range(1, weeks_count + 1):
                primary = focus_items[(w - 1) % len(focus_items)]
                secondary = focus_items[w % len(focus_items)] if len(focus_items) > 1 else "System Design"
                res1 = RESOURCE_MAP.get(
                    primary.lower(),
                    LearningResource(
                        title=f"{primary} Developer Roadmap & Guides",
                        platform="roadmap.sh",
                        url="https://roadmap.sh/",
                    ),
                )
                res2 = RESOURCE_MAP.get(
                    secondary.lower(),
                    LearningResource(
                        title=f"freeCodeCamp {career_title} Curriculum",
                        platform="freeCodeCamp",
                        url="https://www.freecodecamp.org/learn/",
                    ),
                )
                if w == weeks_count:
                    title = f"Capstone Integration & {career_title} Portfolio Polish"
                    topics = [
                        f"End-to-end {career_title} architecture",
                        "Testing, deployment & documentation",
                        "Technical interview storytelling",
                    ]
                    mini_project = f"Ship a deployed capstone combining {primary}, {secondary}, and CI/CD with a README architecture diagram."
                else:
                    title = f"Mastering {primary} & Applied {secondary}"
                    topics = [
                        f"Core fundamentals and patterns in {primary}",
                        f"Hands-on integration with {secondary}",
                        "Best practices, debugging, and edge cases",
                    ]
                    mini_project = f"Build a focused {primary} mini-module applied to a real-world {career_title} workflow."

                weeks.append(
                    {
                        "week_number": w,
                        "title": title,
                        "topics": topics,
                        "mini_project": mini_project,
                        "free_resources": [res1.model_dump(), res2.model_dump()],
                        "estimated_hours": 8 + (w % 4),
                    }
                )
            return {"weeks": weeks}

        llm_out, llm_used = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_LearningPathLLMOutput,
            fallback_fn=fallback_fn,
        )

        weeks = [
            LearningWeek(
                week_number=w.week_number,
                title=w.title,
                topics=w.topics,
                mini_project=w.mini_project,
                free_resources=w.free_resources,
                estimated_hours=w.estimated_hours,
                completed=False,
            )
            for w in llm_out.weeks[:weeks_count]
        ]
        return skill_gaps, weeks, llm_used

    @staticmethod
    def to_out(lp: LearningPath) -> LearningPathOut:
        weeks = [LearningWeek.model_validate(w) for w in (lp.weeks_json or [])]
        return LearningPathOut(
            id=lp.id,
            career_title=lp.career_title,
            skill_gaps=lp.skill_gaps or [],
            weeks=weeks,
            progress_pct=round(lp.progress_pct or 0.0, 1),
            source=lp.source,
            updated_at=lp.updated_at,
        )


learning_service = LearningPathService()
