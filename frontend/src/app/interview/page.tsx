"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Award, CheckCircle2, Loader2, MessageSquareCode, Mic, MicOff, Play, Send, Volume2 } from "lucide-react";
import { apiFetch, StudentProfileOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/input";

interface QuestionItem {
  index: number;
  category: string;
  question: string;
  answer?: string | null;
  clarity?: number | null;
  correctness?: number | null;
  depth?: number | null;
  overall?: number | null;
  feedback?: string | null;
  model_answer?: string | null;
}

interface InterviewSessionData {
  id: number;
  target_role: string;
  difficulty: string;
  status: string;
  questions: QuestionItem[];
  average_score?: number | null;
  summary?: {
    avg_clarity: number;
    avg_correctness: number;
    avg_depth: number;
    avg_overall_10: number;
    avg_score_100: number;
    strengths: string[];
    weak_areas: string[];
    recommendation: string;
  } | null;
  created_at: string;
}

export default function InterviewPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();

  const [roles, setRoles] = useState<{ id: string; title: string }[]>([]);
  const [targetRole, setTargetRole] = useState("AI / Machine Learning Engineer");
  const [difficulty, setDifficulty] = useState<"Easy" | "Medium" | "Hard">("Medium");
  const [totalQuestions, setTotalQuestions] = useState(4);

  const [sessions, setSessions] = useState<InterviewSessionData[]>([]);
  const [active, setActive] = useState<InterviewSessionData | null>(null);
  const [answer, setAnswer] = useState("");
  const [starting, setStarting] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [listening, setListening] = useState(false);

  const speakQuestion = (text: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      toast({ title: "Text-to-speech not supported in this browser", variant: "info" });
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.rate = 1.0;
    window.speechSynthesis.speak(utter);
  };

  const toggleVoiceInput = () => {
    if (typeof window === "undefined") return;
    const SpeechRec =
      (window as unknown as { SpeechRecognition?: new () => unknown; webkitSpeechRecognition?: new () => unknown })
        .SpeechRecognition ||
      (window as unknown as { webkitSpeechRecognition?: new () => unknown }).webkitSpeechRecognition;

    if (!SpeechRec) {
      toast({
        title: "Voice dictation unavailable",
        description: "Your browser does not support Web SpeechRecognition. Please type your answer.",
        variant: "info",
      });
      return;
    }

    const recognition = new SpeechRec() as {
      lang: string;
      interimResults: boolean;
      onresult: (e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
      onerror: () => void;
      onend: () => void;
      start: () => void;
    };
    recognition.lang = "en-US";
    recognition.interimResults = false;
    setListening(true);
    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript || "";
      setAnswer((prev) => (prev ? `${prev} ${transcript}` : transcript));
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);
    recognition.start();
  };

  useEffect(() => {
    apiFetch<{ careers: { id: string; title: string }[] }>("/api/careers/catalog")
      .then((res) => setRoles(res.careers))
      .catch(() => {});

    if (!authLoading && user) {
      Promise.all([
        apiFetch<InterviewSessionData[]>("/api/interview/sessions"),
        apiFetch<StudentProfileOut>("/api/students/me"),
      ])
        .then(([list, prof]) => {
          setSessions(list);
          if (prof.target_career) setTargetRole(prof.target_career);
          const inProg = list.find((s) => s.status === "in_progress");
          if (inProg) setActive(inProg);
          else if (list.length > 0) setActive(list[0]);
        })
        .catch(() => {});
    }
  }, [authLoading, user]);

  const startSession = async () => {
    setStarting(true);
    try {
      const created = await apiFetch<InterviewSessionData>("/api/interview/start", {
        method: "POST",
        body: JSON.stringify({
          target_role: targetRole,
          difficulty,
          total_questions: totalQuestions,
        }),
      });
      setActive(created);
      setSessions((prev) => [created, ...prev]);
      setAnswer("");
      toast({
        title: "Mock Interview Started",
        description: `${difficulty} ${targetRole} interview ready.`,
        variant: "success",
      });
    } catch (err) {
      toast({
        title: "Could not start interview",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setStarting(false);
    }
  };

  const submitAnswer = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!active || answer.trim().length < 5) return;
    setSubmitting(true);
    try {
      const updated = await apiFetch<InterviewSessionData>(`/api/interview/${active.id}/answer`, {
        method: "POST",
        body: JSON.stringify({ answer: answer.trim() }),
      });
      setActive(updated);
      setSessions((prev) => prev.map((s) => (s.id === updated.id ? updated : s)));
      setAnswer("");
      if (updated.status === "completed") {
        toast({
          title: `Interview Complete! Score: ${updated.average_score}%`,
          description: "Summary report saved to your Career Readiness Score.",
          variant: "success",
        });
      }
    } catch (err) {
      toast({
        title: "Answer submission failed",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setSubmitting(false);
    }
  };

  if (!authLoading && !user) {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Sign in to Start an AI Mock Interview</CardTitle>
          <CardDescription>
            Questions adapt to your Student Profile skills and learning roadmap, and scores feed directly into your Career Readiness Score.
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

  const currentQuestion =
    active && active.status === "in_progress"
      ? active.questions[active.questions.length - 1]
      : null;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="default">Module 7</Badge>
            <Badge variant="outline">Tailored Technical, HR & Behavioral Rounds</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold mt-2">
            AI Interview Preparation Assistant
          </h1>
          <p className="text-sm text-muted-foreground">
            One question at a time, scored on Clarity, Correctness & Depth with a model answer and end-of-session readiness report.
          </p>
        </div>

        <Link href="/dashboard">
          <Button variant="outline">View Career Readiness Score</Button>
        </Link>
      </div>

      {/* Session Setup Bar */}
      <Card>
        <CardContent className="pt-6 grid gap-4 md:grid-cols-12 items-end">
          <div className="md:col-span-5 space-y-1.5">
            <label className="text-xs font-medium">Target Role</label>
            <select
              className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
            >
              {roles.length > 0 ? (
                roles.map((r) => (
                  <option key={r.id} value={r.title}>
                    {r.title}
                  </option>
                ))
              ) : (
                <option value={targetRole}>{targetRole}</option>
              )}
            </select>
          </div>

          <div className="md:col-span-2 space-y-1.5">
            <label className="text-xs font-medium">Difficulty</label>
            <select
              className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value as "Easy" | "Medium" | "Hard")}
            >
              <option value="Easy">Easy</option>
              <option value="Medium">Medium</option>
              <option value="Hard">Hard</option>
            </select>
          </div>

          <div className="md:col-span-2 space-y-1.5">
            <label className="text-xs font-medium">Questions</label>
            <select
              className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
              value={totalQuestions}
              onChange={(e) => setTotalQuestions(Number(e.target.value))}
            >
              <option value={3}>3 Questions</option>
              <option value={4}>4 Questions</option>
              <option value={5}>5 Questions</option>
            </select>
          </div>

          <div className="md:col-span-3">
            <Button className="w-full" onClick={startSession} disabled={starting}>
              {starting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Start New Interview
            </Button>
          </div>
        </CardContent>
      </Card>

      {active && (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Active Q&A Transcript */}
          <div className="lg:col-span-8 space-y-4">
            {active.questions
              .filter((q) => q.answer)
              .map((q) => (
                <Card key={q.index}>
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between gap-2">
                      <Badge variant="secondary">
                        Q{q.index + 1} • {q.category}
                      </Badge>
                      <Badge variant="default">Score: {q.overall}/10</Badge>
                    </div>
                    <CardTitle className="text-base pt-2">{q.question}</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3 text-sm">
                    <div className="rounded-lg bg-secondary/50 p-3">
                      <p className="text-xs font-semibold text-muted-foreground mb-1">Your Answer</p>
                      <p>{q.answer}</p>
                    </div>

                    <div className="grid grid-cols-3 gap-2 text-center text-xs">
                      <div className="rounded-lg border p-2">
                        <span className="text-muted-foreground block">Clarity</span>
                        <span className="font-bold">{q.clarity}/10</span>
                      </div>
                      <div className="rounded-lg border p-2">
                        <span className="text-muted-foreground block">Correctness</span>
                        <span className="font-bold">{q.correctness}/10</span>
                      </div>
                      <div className="rounded-lg border p-2">
                        <span className="text-muted-foreground block">Depth</span>
                        <span className="font-bold">{q.depth}/10</span>
                      </div>
                    </div>

                    <p className="text-xs text-muted-foreground">
                      <span className="font-semibold text-foreground">Feedback: </span>
                      {q.feedback}
                    </p>
                    <p className="text-xs text-emerald-700 dark:text-emerald-300 bg-emerald-500/10 rounded-lg p-2.5">
                      <span className="font-semibold">Model Answer: </span>
                      {q.model_answer}
                    </p>
                  </CardContent>
                </Card>
              ))}

            {/* Current Pending Question */}
            {currentQuestion && (
              <Card className="border-primary/40">
                <CardHeader>
                  <div className="flex items-center justify-between gap-2">
                    <Badge variant="default">
                      Question {currentQuestion.index + 1} • {currentQuestion.category}
                    </Badge>
                    <div className="flex items-center gap-2">
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        onClick={() => speakQuestion(currentQuestion.question)}
                        title="Read question aloud"
                      >
                        <Volume2 className="h-3.5 w-3.5" />
                        Speak
                      </Button>
                      <span className="text-xs text-muted-foreground hidden sm:inline">
                        {active.target_role} ({active.difficulty})
                      </span>
                    </div>
                  </div>
                  <CardTitle className="text-lg pt-2">{currentQuestion.question}</CardTitle>
                </CardHeader>
                <CardContent>
                  <form onSubmit={submitAnswer} className="space-y-3">
                    <Textarea
                      rows={4}
                      placeholder="Write or dictate a structured answer (aim for context, technical approach, trade-offs, and outcome)..."
                      value={answer}
                      onChange={(e) => setAnswer(e.target.value)}
                      disabled={submitting}
                    />
                    <div className="flex flex-wrap gap-2">
                      <Button type="submit" disabled={submitting || answer.trim().length < 5}>
                        {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                        Submit Answer
                      </Button>
                      <Button
                        type="button"
                        variant={listening ? "destructive" : "outline"}
                        onClick={toggleVoiceInput}
                        disabled={submitting}
                      >
                        {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                        {listening ? "Listening..." : "Voice Answer"}
                      </Button>
                    </div>
                  </form>
                </CardContent>
              </Card>
            )}

            {/* Final Summary Report */}
            {active.status === "completed" && active.summary && (
              <Card className="border-emerald-500/40 bg-emerald-500/5">
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Award className="h-5 w-5 text-emerald-600" />
                    Interview Summary Report ({active.summary.avg_score_100}%)
                  </CardTitle>
                  <CardDescription>{active.summary.recommendation}</CardDescription>
                </CardHeader>
                <CardContent className="grid gap-4 sm:grid-cols-2 text-sm">
                  <div className="space-y-1.5">
                    <p className="font-semibold text-emerald-600 flex items-center gap-1">
                      <CheckCircle2 className="h-4 w-4" />
                      Strengths
                    </p>
                    <ul className="list-disc pl-4 space-y-1 text-xs">
                      {active.summary.strengths.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="space-y-1.5">
                    <p className="font-semibold text-amber-600">Weak Areas to Improve</p>
                    <ul className="list-disc pl-4 space-y-1 text-xs">
                      {active.summary.weak_areas.map((w, i) => (
                        <li key={i}>{w}</li>
                      ))}
                    </ul>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Past Sessions Sidebar */}
          <Card className="lg:col-span-4 h-fit">
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <MessageSquareCode className="h-4 w-4 text-primary" />
                Recent Sessions
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {sessions.map((s) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => setActive(s)}
                  className={`w-full text-left rounded-lg border p-3 transition-colors ${
                    active.id === s.id ? "border-primary bg-primary/5" : "hover:bg-accent"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold truncate">{s.target_role}</span>
                    <Badge variant={s.status === "completed" ? "success" : "warning"}>
                      {s.status === "completed" ? `${s.average_score}%` : "Active"}
                    </Badge>
                  </div>
                  <p className="text-[11px] text-muted-foreground mt-1">
                    {s.difficulty} • {s.questions.length} Qs
                  </p>
                </button>
              ))}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
