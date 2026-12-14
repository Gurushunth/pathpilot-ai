import json
from pathlib import Path

import numpy as np
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.schemas import AdmissionChatResponse, AdmissionSource
from app.services.gemini_service import gemini_service

KB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "college_kb.json"


class _AdmissionLLMOutput(BaseModel):
    answer: str
    grounded: bool


class AdmissionAssistantService:
    def __init__(self) -> None:
        self._kb = None
        self._vectorizer = None
        self._matrix = None

    def _ensure_loaded(self) -> None:
        if self._kb is not None:
            return
        with KB_PATH.open("r", encoding="utf-8") as f:
            self._kb = json.load(f)
        docs = [
            f"{entry['title']} {entry['category']} {' '.join(entry.get('keywords', []))} {entry['content']}"
            for entry in self._kb["entries"]
        ]
        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self._matrix = self._vectorizer.fit_transform(docs)

    @property
    def suggested_questions(self) -> list[str]:
        self._ensure_loaded()
        return self._kb.get("suggested_questions", [])

    def answer_question(self, question: str) -> AdmissionChatResponse:
        self._ensure_loaded()
        q_clean = question.strip()
        if not q_clean:
            return AdmissionChatResponse(
                answer="Please enter a question about SVCITM courses, fees, eligibility, deadlines, or campus facilities.",
                grounded=False,
                sources=[],
                suggested_questions=self.suggested_questions,
                llm_used="validation",
            )

        q_vec = self._vectorizer.transform([q_clean])
        sims = cosine_similarity(q_vec, self._matrix)[0]
        ranked_indices = np.argsort(sims)[::-1]

        top_sources: list[AdmissionSource] = []
        top_entries = []
        for idx in ranked_indices[:3]:
            score = float(sims[idx])
            if score >= 0.06:
                entry = self._kb["entries"][idx]
                top_entries.append((entry, score))
                top_sources.append(
                    AdmissionSource(
                        id=entry["id"],
                        title=entry["title"],
                        category=entry["category"],
                        score=round(score, 3),
                    )
                )

        # Strict grounding check: if retrieval finds no relevant chunk, say I don't know immediately
        if not top_entries or top_entries[0][1] < 0.08:
            return AdmissionChatResponse(
                answer=(
                    "I don't know based on our official SVCITM admission knowledge base. "
                    "I can only answer questions about SVCITM programs, tuition & hostel fees, "
                    "eligibility criteria, 2026 deadlines, scholarships, labs, and placements."
                ),
                grounded=False,
                sources=[],
                suggested_questions=self.suggested_questions,
                llm_used="retrieval-guardrail",
            )

        context_text = "\n\n".join(
            f"[{e['category']} - {e['title']}]\n{e['content']}" for e, _ in top_entries
        )
        prompt = gemini_service.load_prompt(
            "admission", context=context_text, question=q_clean
        )

        def fallback_fn() -> dict:
            # Grounded extractive synthesis from top retrieved KB chunks only
            best_entry = top_entries[0][0]
            if len(top_entries) > 1 and top_entries[1][1] >= 0.14:
                synthesized = (
                    f"{best_entry['content']}\n\n"
                    f"Related ({top_entries[1][0]['title']}): {top_entries[1][0]['content']}"
                )
            else:
                synthesized = best_entry["content"]
            return {"answer": synthesized, "grounded": True}

        llm_out, llm_used = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_AdmissionLLMOutput,
            fallback_fn=fallback_fn,
        )

        return AdmissionChatResponse(
            answer=llm_out.answer,
            grounded=llm_out.grounded,
            sources=top_sources if llm_out.grounded else [],
            suggested_questions=self.suggested_questions,
            llm_used=llm_used,
        )


admission_service = AdmissionAssistantService()
