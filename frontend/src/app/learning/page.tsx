"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, CheckSquare, ExternalLink, Loader2, Map, Sparkles, Square } from "lucide-react";
import { apiFetch, StudentProfileOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";

interface LearningResource {
  title: string;
  platform: string;
  url: string;
}

interface LearningWeek {
  week_number: number;
  title: string;
  topics: string[];
  mini_project: string;
  free_resources: LearningResource[];
  estimated_hours: number;
  completed: boolean;
}

interface LearningPathData {
  id: number;
  career_title: string;
  skill_gaps: string[];
  weeks: LearningWeek[];
  progress_pct: number;
  source: string;
}

export default function LearningPathPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();

  const [path, setPath] = useState<LearningPathData | null>(null);
  const [careers, setCareers] = useState<{ id: string; title: string }[]>([]);
  const [selectedCareer, setSelectedCareer] = useState("AI / Machine Learning Engineer");
  const [weeksCount, setWeeksCount] = useState(6);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    apiFetch<{ careers: { id: string; title: string }[] }>("/api/careers/catalog")
      .then((res) => setCareers(res.careers))
      .catch(() => {});

    if (!authLoading && user) {
      Promise.all([
        apiFetch<LearningPathData | null>("/api/learning/current"),
        apiFetch<StudentProfileOut>("/api/students/me"),
      ])
        .then(([lp, prof]) => {
          setPath(lp);
          if (prof.target_career) {
            setSelectedCareer(prof.target_career);
          } else if (lp?.career_title) {
            setSelectedCareer(lp.career_title);
          }
        })
        .catch(() => {})
        .finally(() => setLoading(false));
    } else if (!authLoading) {
      setLoading(false);
    }
  }, [authLoading, user]);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const created = await apiFetch<LearningPathData>("/api/learning/generate", {
        method: "POST",
        body: JSON.stringify({
          career_title: selectedCareer,
          weeks_count: weeksCount,
        }),
      });
      setPath(created);
      toast({
        title: "Personalized Roadmap Ready!",
        description: `${created.weeks.length}-week plan generated for ${created.career_title}.`,
        variant: "success",
      });
    } catch (err) {
      toast({
        title: "Roadmap generation failed",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setGenerating(false);
    }
  };

  const toggleWeek = async (weekNumber: number, currentCompleted: boolean) => {
    if (!path) return;
    try {
      const updated = await apiFetch<LearningPathData>(`/api/learning/${path.id}/progress`, {
        method: "PATCH",
        body: JSON.stringify({
          week_number: weekNumber,
          completed: !currentCompleted,
        }),
      });
      setPath(updated);
      toast({
        title: !currentCompleted ? `Week ${weekNumber} completed!` : `Week ${weekNumber} unchecked`,
        description: `Learning Progress: ${updated.progress_pct}%`,
        variant: "success",
      });
    } catch (err) {
      toast({
        title: "Could not update progress",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    }
  };

  if (!authLoading && !user) {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Sign in to Access Your Learning Path</CardTitle>
          <CardDescription>
            Generate a structured week-by-week roadmap closing your target career skill gaps.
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
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="default">Module 6</Badge>
            <Badge variant="outline">Gemini Structured JSON Roadmap</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold mt-2">
            Personalized Learning Path Generator
          </h1>
          <p className="text-sm text-muted-foreground">
            Week-by-week curriculum tailored to your Target Career and Resume Skill Gaps with live progress tracking.
          </p>
        </div>

        <Link href="/interview">
          <Button variant="outline">
            Practice Mock Interview
            <ArrowRight className="h-4 w-4" />
          </Button>
        </Link>
      </div>

      {/* Generator Controls */}
      <Card>
        <CardContent className="pt-6 grid gap-4 md:grid-cols-12 items-end">
          <div className="md:col-span-6 space-y-1.5">
            <label className="text-xs font-medium">Target Career</label>
            <select
              className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
              value={selectedCareer}
              onChange={(e) => setSelectedCareer(e.target.value)}
            >
              {careers.length > 0 ? (
                careers.map((c) => (
                  <option key={c.id} value={c.title}>
                    {c.title}
                  </option>
                ))
              ) : (
                <option value={selectedCareer}>{selectedCareer}</option>
              )}
            </select>
          </div>

          <div className="md:col-span-3 space-y-1.5">
            <label className="text-xs font-medium">Duration (Weeks)</label>
            <select
              className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
              value={weeksCount}
              onChange={(e) => setWeeksCount(Number(e.target.value))}
            >
              {[4, 6, 8].map((w) => (
                <option key={w} value={w}>
                  {w} Weeks
                </option>
              ))}
            </select>
          </div>

          <div className="md:col-span-3">
            <Button className="w-full" onClick={handleGenerate} disabled={generating}>
              {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              Generate Roadmap
            </Button>
          </div>
        </CardContent>
      </Card>

      {loading ? (
        <div className="flex items-center justify-center py-16 gap-2 text-muted-foreground">
          <Loader2 className="h-5 w-5 animate-spin" />
          Loading your learning roadmap...
        </div>
      ) : !path ? (
        <Card className="p-10 text-center">
          <Map className="h-10 w-10 text-primary mx-auto mb-2 opacity-80" />
          <h3 className="font-semibold">No learning roadmap generated yet</h3>
          <p className="text-sm text-muted-foreground mt-1">
            Click &quot;Generate Roadmap&quot; above to build a structured weekly plan for {selectedCareer}.
          </p>
        </Card>
      ) : (
        <div className="space-y-5">
          {/* Progress Header */}
          <Card className="border-primary/25 bg-primary/5">
            <CardContent className="pt-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-xs text-muted-foreground">Active Roadmap</p>
                  <h2 className="text-lg font-bold">{path.career_title}</h2>
                </div>
                <div className="text-right">
                  <span className="text-2xl font-extrabold text-primary">{path.progress_pct}%</span>
                  <p className="text-xs text-muted-foreground">Completed</p>
                </div>
              </div>
              <Progress value={path.progress_pct} />
              <div className="flex flex-wrap items-center gap-1.5 pt-1">
                <span className="text-xs font-medium text-muted-foreground">Addressing Skill Gaps:</span>
                {path.skill_gaps.map((g) => (
                  <Badge key={g} variant="warning" className="text-[11px]">
                    {g}
                  </Badge>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Week Cards */}
          <div className="grid gap-4 md:grid-cols-2">
            {path.weeks.map((w) => (
              <Card
                key={w.week_number}
                className={w.completed ? "border-emerald-500/50 bg-emerald-500/5" : ""}
              >
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <Badge variant={w.completed ? "success" : "secondary"}>
                          Week {w.week_number}
                        </Badge>
                        <span className="text-xs text-muted-foreground">~{w.estimated_hours} hrs</span>
                      </div>
                      <CardTitle className="text-base mt-2">{w.title}</CardTitle>
                    </div>
                    <button
                      type="button"
                      onClick={() => toggleWeek(w.week_number, w.completed)}
                      className="text-primary hover:scale-105 transition-transform"
                      aria-label={`Mark Week ${w.week_number} complete`}
                    >
                      {w.completed ? (
                        <CheckSquare className="h-6 w-6 text-emerald-600" />
                      ) : (
                        <Square className="h-6 w-6 text-muted-foreground" />
                      )}
                    </button>
                  </div>
                </CardHeader>

                <CardContent className="space-y-3 text-sm">
                  <div>
                    <p className="text-xs font-semibold uppercase text-muted-foreground mb-1">Topics</p>
                    <ul className="list-disc pl-4 space-y-1 text-xs">
                      {w.topics.map((t, idx) => (
                        <li key={idx}>{t}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="rounded-lg border bg-secondary/50 p-3 text-xs">
                    <span className="font-semibold block mb-0.5">Mini-Project Deliverable</span>
                    <span className="text-muted-foreground">{w.mini_project}</span>
                  </div>

                  <div className="space-y-1.5">
                    <p className="text-xs font-semibold uppercase text-muted-foreground flex items-center gap-1">
                      <BookOpen className="h-3.5 w-3.5" />
                      Free Resources
                    </p>
                    <div className="flex flex-col gap-1">
                      {w.free_resources.map((r, idx) => (
                        <a
                          key={idx}
                          href={r.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1.5 text-xs text-primary hover:underline"
                        >
                          <ExternalLink className="h-3 w-3 shrink-0" />
                          <span>
                            {r.title} ({r.platform})
                          </span>
                        </a>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
