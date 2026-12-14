"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, Briefcase, CheckCircle2, Loader2, Sparkles, TrendingUp } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";

interface CareerRec {
  id: string;
  title: string;
  category: string;
  match_pct: number;
  salary_range: string;
  growth_outlook: string;
  description: string;
  required_skills: string[];
  matched_skills: string[];
  skill_gaps: string[];
  why_it_fits: string;
  is_target: boolean;
}

export default function CareersPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();
  const router = useRouter();

  const [recs, setRecs] = useState<CareerRec[]>([]);
  const [loading, setLoading] = useState(true);
  const [selecting, setSelecting] = useState<string | null>(null);

  const loadRecommendations = async () => {
    setLoading(true);
    try {
      const data = await apiFetch<CareerRec[]>("/api/careers/recommend?top_k=12");
      setRecs(data);
    } catch (err) {
      toast({
        title: "Could not load career recommendations",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!authLoading && user) {
      loadRecommendations();
    } else if (!authLoading) {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user]);

  const handleSelectTarget = async (careerTitle: string) => {
    setSelecting(careerTitle);
    try {
      await apiFetch("/api/careers/select", {
        method: "POST",
        body: JSON.stringify({ career_title: careerTitle }),
      });
      setRecs((prev) =>
        prev.map((c) => ({ ...c, is_target: c.title === careerTitle }))
      );
      toast({
        title: "Target Career Locked!",
        description: `${careerTitle} saved to your Student Profile.`,
        variant: "success",
      });
    } catch (err) {
      toast({
        title: "Could not set target career",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setSelecting(null);
    }
  };

  if (!authLoading && !user) {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Sign in for Personalized Career Recommendations</CardTitle>
          <CardDescription>
            Rankings use TF-IDF cosine similarity across 32+ careers matched against your Student Profile skills, interests, and CGPA.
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
            <Badge variant="default">Module 5</Badge>
            <Badge variant="outline">TF-IDF Cosine Similarity • 32 Careers Dataset</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold mt-2">
            Career Recommendation Engine
          </h1>
          <p className="text-sm text-muted-foreground">
            Ranked from your Student Profile (resume skills, interests & CGPA). Pick a Target Career to drive your learning roadmap & mock interviews.
          </p>
        </div>

        <Button onClick={() => router.push("/learning")}>
          Build Learning Path
          <ArrowRight className="h-4 w-4" />
        </Button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20 gap-2 text-muted-foreground">
          <Loader2 className="h-5 w-5 animate-spin" />
          Ranking 32 careers with TF-IDF cosine similarity...
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {recs.map((c) => (
            <Card
              key={c.id}
              className={c.is_target ? "border-primary ring-2 ring-primary/20" : ""}
            >
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <Badge variant="secondary" className="mb-2">
                      {c.category}
                    </Badge>
                    <CardTitle className="text-lg flex items-center gap-2">
                      <Briefcase className="h-4 w-4 text-primary shrink-0" />
                      {c.title}
                    </CardTitle>
                  </div>
                  <div className="text-right shrink-0">
                    <span className="text-2xl font-extrabold text-primary">{c.match_pct}%</span>
                    <p className="text-[11px] text-muted-foreground">Match</p>
                  </div>
                </div>
                <Progress value={c.match_pct} className="mt-2" />
                <CardDescription className="pt-2">{c.description}</CardDescription>
              </CardHeader>

              <CardContent className="space-y-4 text-sm">
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="rounded-lg bg-secondary/60 p-2.5">
                    <span className="text-muted-foreground block">Salary Range</span>
                    <span className="font-semibold">{c.salary_range}</span>
                  </div>
                  <div className="rounded-lg bg-secondary/60 p-2.5">
                    <span className="text-muted-foreground block">Growth Outlook</span>
                    <span className="font-semibold text-emerald-600 dark:text-emerald-400 flex items-center gap-1">
                      <TrendingUp className="h-3.5 w-3.5" />
                      {c.growth_outlook}
                    </span>
                  </div>
                </div>

                <div className="rounded-lg border bg-primary/5 p-3 text-xs flex items-start gap-2">
                  <Sparkles className="h-4 w-4 text-primary shrink-0 mt-0.5" />
                  <p>
                    <span className="font-semibold">Why it fits: </span>
                    {c.why_it_fits}
                  </p>
                </div>

                <div className="space-y-2">
                  <div className="flex flex-wrap gap-1.5">
                    {c.matched_skills.map((s) => (
                      <Badge key={s} variant="success" className="text-[11px]">
                        ✓ {s}
                      </Badge>
                    ))}
                    {c.skill_gaps.map((g) => (
                      <Badge key={g} variant="warning" className="text-[11px]">
                        Gap: {g}
                      </Badge>
                    ))}
                  </div>
                </div>

                <div className="pt-1 flex gap-2">
                  {c.is_target ? (
                    <Button variant="secondary" className="w-full" disabled>
                      <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                      Selected Target Career
                    </Button>
                  ) : (
                    <Button
                      className="w-full"
                      variant="outline"
                      disabled={selecting === c.title}
                      onClick={() => handleSelectTarget(c.title)}
                    >
                      {selecting === c.title && <Loader2 className="h-4 w-4 animate-spin" />}
                      Set as Target Career
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
