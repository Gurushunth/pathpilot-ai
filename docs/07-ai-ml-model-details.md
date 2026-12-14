# 7. AI / ML Model Details

## 7.1 Student Performance Prediction Model
- **Task:** Multi-class classification predicting academic outcome (`Distinction`, `Pass`, `At-Risk`) plus letter-grade mapping and risk probability.
- **Training Script:** `backend/ml/train_model.py`
- **Model Artifact:** `backend/ml/performance_model.joblib`
- **Evaluation Artifact:** `backend/ml/model_metrics.json`

### Input Features (6)
1. `attendance_pct` — Percentage of classes attended (0–100)
2. `internal_marks` — Mid-term/internal assessment score (0–100)
3. `assignment_scores` — Continuous assignment evaluation (0–100)
4. `study_hours` — Self-reported weekly study hours
5. `previous_gpa` — Prior semester CGPA (0–10)
6. `participation_score` — Class & lab engagement score (0–10)

### Model Comparison (80/20 Stratified Split: 1,200 Train / 300 Test)

| Model | Accuracy | Precision (Weighted) | Recall (Weighted) | F1 (Weighted) |
|---|---|---|---|---|
| **RandomForestClassifier (Selected)** | **0.9100 (91.0%)** | **0.9094** | **0.9100** | **0.9088** |
| GradientBoostingClassifier | 0.9000 (90.0%) | 0.9001 | 0.9000 | 0.8997 |

### Per-Class Test Metrics (Selected RandomForestClassifier)

| Class | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| `At-Risk` | 0.9149 | 0.8431 | 0.8776 | 51 |
| `Distinction` | 0.8810 | 0.7872 | 0.8315 | 47 |
| `Pass` | 0.9147 | 0.9554 | 0.9346 | 202 |
| **Weighted Avg** | **0.9094** | **0.9100** | **0.9088** | **300** |

### Confusion Matrix (Labels: `["At-Risk", "Distinction", "Pass"]`)
```text
[[ 43,   0,   8],
 [  0,  37,  10],
 [  4,   5, 193]]
```

### Global Feature Importances & Local Explainability
- `attendance_pct`: **0.4414**
- `internal_marks`: **0.1801**
- `study_hours`: **0.1276**
- `assignment_scores`: **0.1097**
- `previous_gpa`: **0.0844**
- `participation_score`: **0.0567**

At inference time, PathPilot AI computes SHAP-style directional impact scores per feature (`feature_importance * z_score * 100`) relative to cohort means so students and faculty see *why* a prediction leans positive or at-risk.

---

## 7.2 NLP & Retrieval Models
1. **Admission Grounded Retrieval:** `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))` + cosine similarity over `college_kb.json` chunks with a minimum similarity threshold (`0.08`) to block ungrounded answers.
2. **Career Recommendation Ranking:** `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))` cosine similarity blended with required/preferred skill overlap and CGPA eligibility across 32 careers.
3. **Deterministic + LLM Resume ATS Scorer:** Hybrid keyword/section/quantification scorer (0–100) paired with Gemini bullet rewriting.
