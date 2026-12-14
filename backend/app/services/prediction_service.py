import json
from pathlib import Path

import joblib
import pandas as pd
from pydantic import BaseModel

from app.schemas import (
    FactorContribution,
    PerformancePredictRequest,
    PerformancePredictResponse,
)
from app.services.gemini_service import gemini_service

ML_DIR = Path(__file__).resolve().parent.parent.parent / "ml"
MODEL_PATH = ML_DIR / "performance_model.joblib"
METRICS_PATH = ML_DIR / "model_metrics.json"

FEATURE_LABELS = {
    "attendance_pct": "Attendance (%)",
    "internal_marks": "Internal Exam Marks",
    "assignment_scores": "Assignment Scores",
    "study_hours": "Weekly Study Hours",
    "previous_gpa": "Previous CGPA",
    "participation_score": "Class Participation",
}


class _SuggestionsLLMOutput(BaseModel):
    suggestions: list[str]


class PerformancePredictionService:
    def __init__(self) -> None:
        self._artifact = None
        self._metrics = None

    def _ensure_loaded(self) -> None:
        if self._artifact is None:
            if not MODEL_PATH.exists():
                from ml.train_model import train_and_save

                train_and_save()
            self._artifact = joblib.load(MODEL_PATH)
        if self._metrics is None and METRICS_PATH.exists():
            with METRICS_PATH.open("r", encoding="utf-8") as f:
                self._metrics = json.load(f)

    def get_metrics(self) -> dict:
        self._ensure_loaded()
        return self._metrics or {}

    def predict(self, req: PerformancePredictRequest) -> PerformancePredictResponse:
        self._ensure_loaded()
        model = self._artifact["model"]
        features = self._artifact["features"]
        means = self._artifact["feature_means"]
        stds = self._artifact["feature_stds"]
        importances = self._artifact["feature_importances"]

        row = {
            "attendance_pct": req.attendance_pct,
            "internal_marks": req.internal_marks,
            "assignment_scores": req.assignment_scores,
            "study_hours": req.study_hours,
            "previous_gpa": req.previous_gpa,
            "participation_score": req.participation_score,
        }
        X_df = pd.DataFrame([row])[features]
        probs = model.predict_proba(X_df)[0]
        classes = list(model.classes_)
        prob_map = {cls: float(p) for cls, p in zip(classes, probs)}

        pred_idx = int(probs.argmax())
        predicted_result = classes[pred_idx]
        confidence = round(float(probs[pred_idx]) * 100.0, 1)

        at_risk_prob = round(prob_map.get("At-Risk", 0.0) * 100.0, 1)
        pass_prob = round(
            (prob_map.get("Pass", 0.0) + prob_map.get("Distinction", 0.0)) * 100.0, 1
        )
        at_risk = predicted_result == "At-Risk" or at_risk_prob >= 45.0

        # Estimate predicted letter grade consistently
        est_score = (
            0.25 * req.attendance_pct
            + 0.32 * req.internal_marks
            + 0.22 * req.assignment_scores
            + 0.8 * req.study_hours
            + 2.1 * req.previous_gpa
        )
        if predicted_result == "At-Risk" and est_score < 50:
            predicted_grade = "F"
        elif predicted_result == "Distinction" and est_score >= 86:
            predicted_grade = "A+"
        elif est_score >= 78:
            predicted_grade = "A"
        elif est_score >= 67:
            predicted_grade = "B"
        elif est_score >= 55:
            predicted_grade = "C"
        else:
            predicted_grade = "D"

        # SHAP-style directional factor contribution: importance * standardized deviation from cohort mean
        factors: list[FactorContribution] = []
        for feat in features:
            val = float(row[feat])
            mean = float(means[feat])
            std = float(stds[feat]) or 1.0
            imp = float(importances[feat])
            z = (val - mean) / std
            impact = round(imp * z * 100.0, 2)
            factors.append(
                FactorContribution(
                    feature=feat,
                    label=FEATURE_LABELS.get(feat, feat),
                    value=round(val, 2),
                    cohort_mean=round(mean, 2),
                    importance=round(imp * 100.0, 1),
                    impact_score=impact,
                    direction="positive" if impact >= 0 else "negative",
                )
            )
        factors.sort(key=lambda f: abs(f.impact_score), reverse=True)
        top_factors = factors[:5]

        factors_summary = ", ".join(
            f"{f.label}: {f.value} (cohort avg {f.cohort_mean}, impact {f.impact_score:+.1f})"
            for f in top_factors
        )
        prompt = gemini_service.load_prompt(
            "performance",
            attendance_pct=req.attendance_pct,
            internal_marks=req.internal_marks,
            assignment_scores=req.assignment_scores,
            study_hours=req.study_hours,
            previous_gpa=req.previous_gpa,
            participation_score=req.participation_score,
            predicted_result=predicted_result,
            predicted_grade=predicted_grade,
            at_risk=at_risk,
            top_factors=factors_summary,
        )

        def fallback_fn() -> dict:
            tips: list[str] = []
            if req.attendance_pct < 78:
                tips.append(
                    f"Raise class attendance from {req.attendance_pct:.0f}% to at least 85% by locking a weekly class schedule and avoiding back-to-back absences."
                )
            if req.internal_marks < 72:
                tips.append(
                    f"Target +12 points on internal assessments (currently {req.internal_marks:.0f}/100) by solving past two mid-term papers under timed conditions."
                )
            if req.assignment_scores < 75:
                tips.append(
                    f"Improve assignment scores (currently {req.assignment_scores:.0f}/100) by submitting drafts 48 hours early and checking rubric checklists."
                )
            if req.study_hours < 12:
                tips.append(
                    f"Increase focused self-study from {req.study_hours:.1f} to 14-16 hrs/week using three 90-minute deep-work blocks."
                )
            if req.participation_score < 7:
                tips.append(
                    "Boost class participation by preparing 2 questions before each lab/lecture and contributing during group reviews."
                )
            defaults = [
                "Maintain an 85%+ attendance buffer across all core courses to stay safely out of the academic at-risk threshold.",
                "Pair weekly active-recall quizzes with peer study reviews to convert lecture notes into exam-ready mastery.",
                "Schedule a 20-minute biweekly check-in with your course instructor to address tricky concepts early.",
            ]
            for d in defaults:
                if len(tips) >= 3:
                    break
                if d not in tips:
                    tips.append(d)
            return {"suggestions": tips[:3]}

        llm_out, llm_used = gemini_service.generate_json(
            prompt=prompt,
            schema_cls=_SuggestionsLLMOutput,
            fallback_fn=fallback_fn,
        )

        return PerformancePredictResponse(
            predicted_grade=predicted_grade,
            predicted_result=predicted_result,
            at_risk=at_risk,
            at_risk_probability=at_risk_prob,
            pass_probability=pass_prob,
            confidence=confidence,
            top_factors=top_factors,
            suggestions=llm_out.suggestions[:3],
            model_metrics={
                "model_name": self._artifact["model_name"],
                "accuracy": (self._metrics or {}).get("accuracy"),
                "f1_weighted": (self._metrics or {}).get("f1_weighted"),
            },
            llm_used=llm_used,
        )


prediction_service = PerformancePredictionService()
