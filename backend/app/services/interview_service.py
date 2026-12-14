from typing import Optional

from pydantic import BaseModel

from app.models import InterviewSession, LearningPath, StudentProfile
from app.schemas import InterviewQuestionItem, InterviewSessionOut
from app.services.gemini_service import gemini_service


class _GeneratedQuestionLLM(BaseModel):
    question: str


class _EvaluateAnswerLLM(BaseModel):
    clarity: float
    correctness: float
    depth: float
    feedback: str
    model_answer: str


class _SummaryReportLLM(BaseModel):
    strengths: list[str]
    weak_areas: list[str]
    recommendation: str


CATEGORIES = ["Technical", "Behavioral", "Technical", "HR", "Technical", "Behavioral", "Technical", "HR"]


class InterviewService:
    def generate_question(
        self,
        profile: StudentProfile,
        latest_lp: Optional[LearningPath],
        target_role: str,
        difficulty: str,
        index: int,
        previous_questions: list[str],
    ) -> tuple[str, str]:
        category = CATEGORIES[index % len(CATEGORIES)]
        skills_str = ", ".join(profile.skills or ["Python", "SQL", "Problem Solving"])
        lp_focus = (
            ", ".join(latest_lp.skill_gaps[:4])
            if latest_lp and latest_lp.skill_gaps
            else "core engineering fundamentals"
        )

        extra = (
            f"Generate ONE {difficulty}-level {category} interview question tailored to {target_role}. "
            f"Avoid repeating these earlier questions: {previous_questions}.\n"
            'Schema: {"question": "string"}'
        )
        prompt = gemini_service.load_prompt(
            "interview",
            mode="GENERATE_QUESTION",
            target_role=target_role,
            difficulty=difficulty,
            skills=skills_str,
            learning_focus=lp_focus,
            category=category,
            extra_instructions=extra,
        )

        primary_skill = (profile.skills[0] if profile.skills else "Python")
        gap_skill = (latest_lp.skill_gaps[0] if latest_lp and latest_lp.skill_gaps else "system design")

        def fallback_fn() -> dict:
            bank = {
                "Technical": [
                    f"How would you design and validate a production {primary_skill} pipeline for a {target_role} use case, and what bottlenecks would you monitor?",
                    f"You are learning {gap_skill} for {target_role}. Explain a core trade-off or failure mode in {gap_skill} and how you mitigate it.",
                    f"Walk through how you debugged a challenging bug or performance issue in a project using {primary_skill}.",
                    f"At {difficulty} difficulty: how do you ensure reliability, testability, and security in a {target_role} system?",
                ],
                "Behavioral": [
                    f"Tell me about a time you had to quickly learn an unfamiliar technology like {gap_skill} under a tight deadline. How did you approach it?",
                    "Describe a disagreement in a team project over technical design. How did you resolve it constructively?",
                ],
                "HR": [
                    f"Why are you targeting the {target_role} path, and how do your academic projects and current skills prepare you for it?",
                    "Where do you see your biggest skill growth area over the next 6 months, and how are you addressing it?",
                ],
            }
            options = bank[category]
            q_text = options[index % len(options)]
            return {"question": q_text}

        llm_out, _ = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_GeneratedQuestionLLM,
            fallback_fn=fallback_fn,
        )
        return category, llm_out.question

    def evaluate_answer(
        self,
        profile: StudentProfile,
        target_role: str,
        difficulty: str,
        category: str,
        question: str,
        answer: str,
    ) -> dict:
        skills_str = ", ".join(profile.skills or ["Python", "SQL"])
        extra = (
            f"Question: {question}\n"
            f"Candidate Answer: {answer}\n\n"
            "Score the answer from 0 to 10 on clarity, correctness, and depth. Provide constructive feedback and a concise model answer.\n"
            'Schema: {"clarity": float, "correctness": float, "depth": float, "feedback": string, "model_answer": string}'
        )
        prompt = gemini_service.load_prompt(
            "interview",
            mode="EVALUATE_ANSWER",
            target_role=target_role,
            difficulty=difficulty,
            skills=skills_str,
            learning_focus=target_role,
            category=category,
            extra_instructions=extra,
        )

        def fallback_fn() -> dict:
            words = answer.strip().split()
            word_count = len(words)
            low = answer.lower()
            has_structure = any(k in low for k in ["first", "because", "therefore", "example", "for instance", "result", "metric", "test", "trade-off", "architecture"])
            has_tech = any(s.lower() in low for s in (profile.skills or ["python", "api", "data", "model", "system", "sql", "docker"]))

            clarity = min(9.5, 4.5 + min(word_count / 15.0, 3.5) + (1.2 if has_structure else 0.0))
            correctness = min(9.5, 4.5 + min(word_count / 18.0, 3.0) + (1.5 if has_tech else 0.3))
            depth = min(9.5, 3.8 + min(word_count / 14.0, 4.0) + (1.2 if has_structure and has_tech else 0.0))

            if word_count < 15:
                feedback = "Your answer is quite brief. Expand with concrete architecture steps, trade-offs, and a measurable outcome from your own project."
            elif has_tech and has_structure:
                feedback = "Well-structured response with relevant technical grounding. Adding specific metrics or edge-case handling would make it stand out."
            else:
                feedback = "Clear core idea, though it would benefit from stronger technical specifics and a STAR-style concrete example."

            model_answer = (
                f"A strong {category} answer for {target_role} states the problem context clearly, "
                f"explains the concrete technical or collaborative steps taken (e.g., leveraging {profile.skills[0] if profile.skills else 'core engineering'} best practices), "
                "addresses edge cases or trade-offs, and closes with a quantified outcome."
            )
            return {
                "clarity": round(clarity, 1),
                "correctness": round(correctness, 1),
                "depth": round(depth, 1),
                "feedback": feedback,
                "model_answer": model_answer,
            }

        llm_out, _ = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_EvaluateAnswerLLM,
            fallback_fn=fallback_fn,
        )
        c = round(min(max(llm_out.clarity, 0.0), 10.0), 1)
        k = round(min(max(llm_out.correctness, 0.0), 10.0), 1)
        d = round(min(max(llm_out.depth, 0.0), 10.0), 1)
        overall = round((c + k + d) / 3.0, 1)
        return {
            "clarity": c,
            "correctness": k,
            "depth": d,
            "overall": overall,
            "feedback": llm_out.feedback,
            "model_answer": llm_out.model_answer,
        }

    def generate_summary(
        self,
        target_role: str,
        difficulty: str,
        questions: list[dict],
    ) -> dict:
        avg_clarity = round(sum(q.get("clarity", 0) for q in questions) / max(len(questions), 1), 1)
        avg_correct = round(sum(q.get("correctness", 0) for q in questions) / max(len(questions), 1), 1)
        avg_depth = round(sum(q.get("depth", 0) for q in questions) / max(len(questions), 1), 1)
        avg_overall = round(sum(q.get("overall", 0) for q in questions) / max(len(questions), 1), 1)

        transcript = "\n".join(
            f"Q{q['index']+1} ({q['category']}): {q['question']} -> Score {q.get('overall')}/10"
            for q in questions
        )
        extra = (
            f"Summarize this completed mock interview:\n{transcript}\n\n"
            'Schema: {"strengths": [string], "weak_areas": [string], "recommendation": string}'
        )
        prompt = gemini_service.load_prompt(
            "interview",
            mode="SUMMARY_REPORT",
            target_role=target_role,
            difficulty=difficulty,
            skills=target_role,
            learning_focus=target_role,
            category="Overall",
            extra_instructions=extra,
        )

        def fallback_fn() -> dict:
            strengths = []
            weak_areas = []
            if avg_clarity >= 7.0:
                strengths.append(f"Clear structured communication (avg clarity {avg_clarity}/10)")
            else:
                weak_areas.append(f"Answer structure and conciseness (avg clarity {avg_clarity}/10)")
            if avg_correct >= 7.0:
                strengths.append(f"Solid technical accuracy for {target_role} (avg correctness {avg_correct}/10)")
            else:
                weak_areas.append(f"Core technical precision for {target_role} (avg correctness {avg_correct}/10)")
            if avg_depth >= 7.0:
                strengths.append(f"Good depth and trade-off reasoning (avg depth {avg_depth}/10)")
            else:
                weak_areas.append(f"Implementation depth, edge cases, and quantified examples (avg depth {avg_depth}/10)")

            if not strengths:
                strengths.append("Completed full interview flow and demonstrated willingness to reason through problems")
            if not weak_areas:
                weak_areas.append("Continue practicing Hard-tier system design & edge-case scenarios")

            return {
                "strengths": strengths,
                "weak_areas": weak_areas,
                "recommendation": (
                    f"Overall mock interview score: {avg_overall}/10 ({avg_overall * 10:.0f}%). "
                    "Focus on STAR-formatted examples and tying answers back to your learning path projects."
                ),
            }

        llm_out, _ = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_SummaryReportLLM,
            fallback_fn=fallback_fn,
        )
        return {
            "avg_clarity": avg_clarity,
            "avg_correctness": avg_correct,
            "avg_depth": avg_depth,
            "avg_overall_10": avg_overall,
            "avg_score_100": round(avg_overall * 10.0, 1),
            "strengths": llm_out.strengths,
            "weak_areas": llm_out.weak_areas,
            "recommendation": llm_out.recommendation,
        }

    @staticmethod
    def to_out(session: InterviewSession) -> InterviewSessionOut:
        return InterviewSessionOut(
            id=session.id,
            target_role=session.target_role,
            difficulty=session.difficulty,
            status=session.status,
            questions=[InterviewQuestionItem.model_validate(q) for q in (session.questions_json or [])],
            average_score=session.average_score,
            summary=session.summary_json,
            created_at=session.created_at,
        )


interview_service = InterviewService()
