"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, CheckCircle2, LineChart, Loader2, Sparkles } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiFetch, StudentProfileOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";

interface FactorItem {
  feature: string;
  label: string;
  value: number;
  cohort_mean: number;
  importance: number;
  impact_score: number;
  direction: "positive" | "negative";
}

interface PredictionResult {
  predicted_grade: string;
  predicted_result: string;
  at_risk: boolean;
  at_risk_probability: number;
  pass_probability: number;
  confidence: number;
  top_factors: FactorItem[];
  suggestions: string[];
  model_metrics: {
    model_name?: string;
    accuracy?: number;
    f1_weighted?: number;
  };
  llm_used: string;
}

export default function PerformancePredictionPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();

  const [attendance, setAttendance] = useState(86);
  const [internalMarks, setInternalMarks] = useState(80);
  const [assignmentScores, setAssignmentScores] = useState(84);
  const [studyHours, setStudyHours] = useState(15);
  const [previousGpa, setPreviousGpa] = useState(8.2);
  const [participation, setParticipation] = useState(8.0);

  const [predicting, setPredicting] = useState(false);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [metrics, setMetrics] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    apiFetch<Record<string, unknown>>("/api/prediction/metrics")
      .then(setMetrics)
      .catch(() => {});

    if (user) {
      apiFetch<StudentProfileOut>("/api/students/me")
        .then((p) => {
          setAttendance(p.attendance_pct);
          setInternalMarks(p.internal_marks);
          setAssignmentScores(p.assignment_scores);
          setStudyHours(p.study_hours);
          setPreviousGpa(p.cgpa);
          setParticipation(p.participation_score);
        })
        .catch(() => {});
    }
  }, [user]);

  const runPrediction = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    setPredicting(true);
    try {
      const data = await apiFetch<PredictionResult>("/api/prediction/predict", {
        method: "POST",
        body: JSON.stringify({
          attendance_pct: Number(attendance),
          internal_marks: Number(internalMarks),
          assignment_scores: Number(assignmentScores),
          study_hours: Number(studyHours),
          previous_gpa: Number(previousGpa),
          participation_score: Number(participation),
          save_to_profile: true,
        }),
      });
      setResult(data);
      toast({
        title: `Prediction: ${data.predicted_result} (${data.predicted_grade})`,
        description: "Student Profile updated with ML prediction.",
        variant: data.at_risk ? "info" : "success",
      });
    } catch (err) {
      toast({
        title: "Prediction failed",
        description: err instanceof Error ? err.message : "Sign in first.",
        variant: "error",
      });
    } finally {
      setPredicting(false);
    }
  };

  if (!authLoading && !user) {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Sign in to run Performance Prediction</CardTitle>
          <CardDescription>
            Predictions load your Student Profile metrics and save academic risk flags directly.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Link href="/login">
            <Button>Go to Demo Login</Button>
          </Link>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="default">Module 3</Badge>
            <Badge variant="outline">
              Scikit-Learn {String(metrics?.selected_model || "Ensemble")} • 1,500 Rows
            </Badge>
            {typeof metrics?.accuracy === "number" && (
              <Badge variant="success">
                Test Accuracy: {(metrics.accuracy * 100).toFixed(1)}%
              </Badge>
            )}
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold mt-2">
            Student Performance Prediction
          </h1>
          <p className="text-sm text-muted-foreground">
            Predict final grade, academic at-risk flag, SHAP-style factor contributions, and 3 AI improvement recommendations.
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Input Form */}
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <LineChart className="h-5 w-5 text-primary" />
              Student Academic Features
            </CardTitle>
            <CardDescription>
              Pre-filled from your Student Profile. Adjust sliders/values to simulate scenarios.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={runPrediction} className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="text-xs font-medium">Attendance (%)</label>
                  <Input
                    type="number"
                    min={0}
                    max={100}
                    step="0.5"
                    value={attendance}
                    onChange={(e) => setAttendance(Number(e.target.value))}
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Internal Marks (/100)</label>
                  <Input
                    type="number"
                    min={0}
                    max={100}
                    step="0.5"
                    value={internalMarks}
                    onChange={(e) => setInternalMarks(Number(e.target.value))}
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Assignment Score (/100)</label>
                  <Input
                    type="number"
                    min={0}
                    max={100}
                    step="0.5"
                    value={assignmentScores}
                    onChange={(e) => setAssignmentScores(Number(e.target.value))}
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Study Hours / Week</label>
                  <Input
                    type="number"
                    min={0}
                    max={60}
                    step="0.5"
                    value={studyHours}
                    onChange={(e) => setStudyHours(Number(e.target.value))}
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Previous CGPA (/10)</label>
                  <Input
                    type="number"
                    min={0}
                    max={10}
                    step="0.1"
                    value={previousGpa}
                    onChange={(e) => setPreviousGpa(Number(e.target.value))}
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Participation (/10)</label>
                  <Input
                    type="number"
                    min={0}
                    max={10}
                    step="0.5"
                    value={participation}
                    onChange={(e) => setParticipation(Number(e.target.value))}
                  />
                </div>
              </div>

              <div className="flex gap-2">
                <Button type="submit" className="flex-1" disabled={predicting}>
                  {predicting && <Loader2 className="h-4 w-4 animate-spin" />}
                  Predict Performance
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    setAttendance(56);
                    setInternalMarks(48);
                    setAssignmentScores(52);
                    setStudyHours(5);
                    setPreviousGpa(5.6);
                    setParticipation(3.5);
                  }}
                >
                  Simulate At-Risk
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>

        {/* Prediction Output */}
        <div className="lg:col-span-7 space-y-6">
          {!result ? (
            <Card className="h-full flex items-center justify-center p-10 text-center">
              <div className="space-y-2 max-w-sm">
                <LineChart className="h-10 w-10 text-primary mx-auto opacity-80" />
                <h3 className="font-semibold">Run a prediction to inspect ML insights</h3>
                <p className="text-sm text-muted-foreground">
                  Click &quot;Predict Performance&quot; to compute grade, risk probability, top contributing factors, and 3 AI suggestions.
                </p>
              </div>
            </Card>
          ) : (
            <>
              <Card>
                <CardHeader className="pb-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <CardTitle className="text-base">ML Forecast Result</CardTitle>
                    <Badge variant={result.at_risk ? "destructive" : "success"} className="gap-1">
                      {result.at_risk ? (
                        <AlertTriangle className="h-3.5 w-3.5" />
                      ) : (
                        <CheckCircle2 className="h-3.5 w-3.5" />
                      )}
                      {result.at_risk ? "AT-RISK FLAG" : "ON TRACK"}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="grid gap-4 sm:grid-cols-3">
                  <div className="rounded-xl border p-3.5 bg-secondary/40">
                    <p className="text-xs text-muted-foreground">Predicted Outcome</p>
                    <p className="text-xl font-bold mt-1">
                      {result.predicted_result} ({result.predicted_grade})
                    </p>
                  </div>
                  <div className="rounded-xl border p-3.5 bg-secondary/40">
                    <p className="text-xs text-muted-foreground">Pass / Distinction Prob.</p>
                    <p className="text-xl font-bold mt-1 text-emerald-600">
                      {result.pass_probability}%
                    </p>
                  </div>
                  <div className="rounded-xl border p-3.5 bg-secondary/40">
                    <p className="text-xs text-muted-foreground">At-Risk Probability</p>
                    <p className="text-xl font-bold mt-1 text-amber-600">
                      {result.at_risk_probability}%
                    </p>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="text-base">
                    Top Contributing Factors (SHAP-Style Deviation Impact)
                  </CardTitle>
                  <CardDescription>
                    Positive values push above cohort average; negative values pull toward at-risk.
                  </CardDescription>
                </CardHeader>
                <CardContent className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={result.top_factors} layout="vertical" margin={{ left: 30 }}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                      <XAxis type="number" tick={{ fontSize: 11 }} />
                      <YAxis type="category" dataKey="label" width={135} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <ReferenceLine x={0} stroke="#888" />
                      <Bar dataKey="impact_score" radius={[4, 4, 4, 4]}>
                        {result.top_factors.map((f) => (
                          <Cell
                            key={f.feature}
                            fill={f.direction === "positive" ? "#10b981" : "#ef4444"}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-3">
                  <CardTitle className="text-base flex items-center gap-2">
                    <Sparkles className="h-4 w-4 text-primary" />
                    3 Personalized Improvement Suggestions
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-2.5">
                  {result.suggestions.map((tip, idx) => (
                    <div key={idx} className="flex items-start gap-3 rounded-lg border bg-secondary/40 p-3 text-sm">
                      <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground text-xs font-bold">
                        {idx + 1}
                      </span>
                      <p>{tip}</p>
                    </div>
                  ))}
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
