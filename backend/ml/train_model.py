import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ML_DIR = Path(__file__).resolve().parent

FEATURES = [
    "attendance_pct",
    "internal_marks",
    "assignment_scores",
    "study_hours",
    "previous_gpa",
    "participation_score",
]


def generate_synthetic_dataset(n_rows: int = 1500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    previous_gpa = np.clip(rng.normal(7.4, 1.25, n_rows), 4.0, 10.0)
    study_hours = np.clip(rng.normal(13.5, 5.5, n_rows) + (previous_gpa - 7.0) * 1.1, 2.0, 35.0)
    attendance_pct = np.clip(rng.normal(79.0, 11.5, n_rows) + (study_hours - 13.0) * 0.45, 42.0, 100.0)
    participation_score = np.clip(rng.normal(6.6, 1.8, n_rows) + (attendance_pct - 78.0) * 0.04, 1.0, 10.0)
    internal_marks = np.clip(
        22.0
        + 0.32 * attendance_pct
        + 2.4 * previous_gpa
        + 0.75 * study_hours
        + rng.normal(0, 6.0, n_rows),
        25.0,
        100.0,
    )
    assignment_scores = np.clip(
        24.0
        + 0.30 * attendance_pct
        + 2.1 * previous_gpa
        + 1.6 * participation_score
        + rng.normal(0, 6.5, n_rows),
        30.0,
        100.0,
    )

    composite = (
        0.24 * attendance_pct
        + 0.30 * internal_marks
        + 0.22 * assignment_scores
        + 0.85 * study_hours
        + 2.6 * previous_gpa
        + 1.3 * participation_score
        + rng.normal(0, 3.2, n_rows)
    )

    # Normalize composite roughly onto 0-100 scale
    final_score = np.clip((composite - 20.0) * 0.92, 20.0, 99.0)

    def to_result(row_idx: int) -> str:
        s = final_score[row_idx]
        att = attendance_pct[row_idx]
        if s < 58.0 or att < 65.0:
            return "At-Risk"
        if s >= 80.0 and att >= 82.0:
            return "Distinction"
        return "Pass"

    def to_grade(score: float, res: str) -> str:
        if res == "At-Risk" and score < 48.0:
            return "F"
        if score >= 90:
            return "A+"
        if score >= 80:
            return "A"
        if score >= 70:
            return "B"
        if score >= 58:
            return "C"
        return "D"

    final_result = [to_result(i) for i in range(n_rows)]
    final_grade = [to_grade(final_score[i], final_result[i]) for i in range(n_rows)]

    df = pd.DataFrame(
        {
            "attendance_pct": np.round(attendance_pct, 1),
            "internal_marks": np.round(internal_marks, 1),
            "assignment_scores": np.round(assignment_scores, 1),
            "study_hours": np.round(study_hours, 1),
            "previous_gpa": np.round(previous_gpa, 2),
            "participation_score": np.round(participation_score, 1),
            "final_score": np.round(final_score, 1),
            "final_grade": final_grade,
            "final_result": final_result,
        }
    )
    return df


def train_and_save() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ML_DIR.mkdir(parents=True, exist_ok=True)

    csv_path = DATA_DIR / "student_performance.csv"
    df = generate_synthetic_dataset(n_rows=1500, seed=42)
    df.to_csv(csv_path, index=False)

    X = df[FEATURES]
    y = df["final_result"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    candidates = {
        "RandomForestClassifier": RandomForestClassifier(
            n_estimators=220, max_depth=10, min_samples_leaf=3, random_state=42
        ),
        "GradientBoostingClassifier": GradientBoostingClassifier(
            n_estimators=160, learning_rate=0.08, max_depth=4, random_state=42
        ),
    }

    best_name = ""
    best_model = None
    best_f1 = -1.0
    comparison = {}

    for name, clf in candidates.items():
        clf.fit(X_train, y_train)
        preds = clf.predict(X_test)
        acc = float(accuracy_score(y_test, preds))
        prec = float(precision_score(y_test, preds, average="weighted", zero_division=0))
        rec = float(recall_score(y_test, preds, average="weighted", zero_division=0))
        f1 = float(f1_score(y_test, preds, average="weighted", zero_division=0))
        comparison[name] = {
            "accuracy": round(acc, 4),
            "precision_weighted": round(prec, 4),
            "recall_weighted": round(rec, 4),
            "f1_weighted": round(f1, 4),
        }
        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = clf

    preds = best_model.predict(X_test)
    labels = sorted(y.unique().tolist())
    cm = confusion_matrix(y_test, preds, labels=labels).tolist()
    report = classification_report(y_test, preds, output_dict=True, zero_division=0)

    feature_means = {col: round(float(X[col].mean()), 2) for col in FEATURES}
    feature_stds = {col: round(float(X[col].std()) or 1.0, 2) for col in FEATURES}
    feature_importances = {
        col: round(float(imp), 4)
        for col, imp in zip(FEATURES, best_model.feature_importances_)
    }

    artifact = {
        "model": best_model,
        "model_name": best_name,
        "features": FEATURES,
        "classes": list(best_model.classes_),
        "feature_means": feature_means,
        "feature_stds": feature_stds,
        "feature_importances": feature_importances,
    }
    joblib.dump(artifact, ML_DIR / "performance_model.joblib")

    metrics = {
        "selected_model": best_name,
        "dataset_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "class_distribution": {k: int(v) for k, v in y.value_counts().to_dict().items()},
        "accuracy": comparison[best_name]["accuracy"],
        "precision_weighted": comparison[best_name]["precision_weighted"],
        "recall_weighted": comparison[best_name]["recall_weighted"],
        "f1_weighted": comparison[best_name]["f1_weighted"],
        "labels": labels,
        "confusion_matrix": cm,
        "per_class_report": report,
        "feature_importances": feature_importances,
        "model_comparison": comparison,
    }

    with (ML_DIR / "model_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Trained {best_name} on {len(df)} rows. Accuracy={metrics['accuracy']}, F1={metrics['f1_weighted']}")
    return metrics


if __name__ == "__main__":
    train_and_save()
