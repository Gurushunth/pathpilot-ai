"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, FileSearch, Loader2, Sparkles, UploadCloud, XCircle } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";

interface ResumeResult {
  filename: string;
  ats_score: number;
  breakdown: {
    keywords: number;
    formatting: number;
    sections: number;
    quantified_achievements: number;
  };
  target_role: string;
  extracted_skills: string[];
  matched_skills: string[];
  missing_skills: string[];
  education: string[];
  projects: string[];
  experience: string[];
  bullet_rewrites: { original: string; improved: string; reason: string }[];
  summary_feedback: string;
  jd_match_pct?: number | null;
  jd_missing_skills?: string[];
  saved_to_profile: boolean;
  llm_used: string;
}

export default function ResumeAnalyzerPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();

  const [roles, setRoles] = useState<{ id: string; title: string }[]>([]);
  const [targetRole, setTargetRole] = useState("AI / Machine Learning Engineer");
  const [jobDescription, setJobDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState<ResumeResult | null>(null);

  useEffect(() => {
    apiFetch<{ careers: { id: string; title: string }[] }>("/api/careers/catalog")
      .then((res) => setRoles(res.careers))
      .catch(() => {});
  }, []);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      toast({ title: "Please choose a PDF, DOCX, or TXT resume", variant: "error" });
      return;
    }
    setAnalyzing(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("target_role", targetRole);
      fd.append("job_description", jobDescription);
      fd.append("save_to_profile", "true");

      const res = await apiFetch<ResumeResult>("/api/resume/analyze", {
        method: "POST",
        body: fd,
      });
      setResult(res);
      toast({
        title: `ATS Score: ${res.ats_score}/100`,
        description: `${res.extracted_skills.length} skills saved to your Student Profile.`,
        variant: "success",
      });
    } catch (err) {
      toast({
        title: "Resume analysis failed",
        description: err instanceof Error ? err.message : "Could not parse file.",
        variant: "error",
      });
    } finally {
      setAnalyzing(false);
    }
  };

  const handleAnalyzeSample = async () => {
    setAnalyzing(true);
    try {
      const fd = new FormData();
      fd.append("target_role", targetRole);
      fd.append("job_description", jobDescription);
      fd.append("save_to_profile", "true");
      const res = await apiFetch<ResumeResult>("/api/resume/analyze-sample", {
        method: "POST",
        body: fd,
      });
      setResult(res);
      toast({
        title: `Sample Resume ATS Score: ${res.ats_score}/100`,
        description: `${res.extracted_skills.length} skills saved to your Student Profile.`,
        variant: "success",
      });
    } catch (err) {
      toast({
        title: "Sample analysis failed",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setAnalyzing(false);
    }
  };

  if (!authLoading && !user) {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Sign in to Analyze Your Resume</CardTitle>
          <CardDescription>
            Extracted skills and ATS scores are automatically saved to your unified Student Profile.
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
      <div>
        <div className="flex items-center gap-2">
          <Badge variant="default">Module 4</Badge>
          <Badge variant="outline">pdfplumber + python-docx + Gemini Rewrites</Badge>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold mt-2">AI Resume Analyzer</h1>
        <p className="text-sm text-muted-foreground">
          Upload PDF or DOCX, compute a transparent 0-100 ATS score, spot missing role skills, rewrite weak bullets, and sync to your profile.
        </p>
      </div>

      {/* Upload & Role Panel */}
      <Card>
        <CardContent className="pt-6">
          <form onSubmit={handleAnalyze} className="grid gap-4 md:grid-cols-12 items-end">
            <div className="md:col-span-5 space-y-1.5">
              <label className="text-xs font-medium">Upload Resume (PDF, DOCX, or TXT)</label>
              <label className="flex items-center gap-3 rounded-lg border border-dashed bg-secondary/40 px-4 py-2.5 cursor-pointer hover:bg-secondary/70 transition-colors">
                <UploadCloud className="h-5 w-5 text-primary shrink-0" />
                <span className="text-sm truncate">
                  {file ? file.name : "Choose resume file..."}
                </span>
                <input
                  type="file"
                  accept=".pdf,.docx,.txt"
                  className="hidden"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                />
              </label>
            </div>

            <div className="md:col-span-4 space-y-1.5">
              <label className="text-xs font-medium">Target Role for Skill Comparison</label>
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
                  <option value="AI / Machine Learning Engineer">AI / Machine Learning Engineer</option>
                )}
              </select>
            </div>

            <div className="md:col-span-3 flex gap-2">
              <Button type="submit" className="flex-1" disabled={analyzing}>
                {analyzing ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileSearch className="h-4 w-4" />}
                Analyze
              </Button>
              <Button
                type="button"
                variant="outline"
                disabled={analyzing}
                onClick={handleAnalyzeSample}
                title="Analyze the bundled sample_resume.docx"
              >
                Sample
              </Button>
            </div>

            <div className="md:col-span-12 space-y-1.5">
              <label className="text-xs font-medium">
                Job Description Matcher (Optional — paste a real job/internship JD to check alignment)
              </label>
              <Textarea
                rows={2}
                placeholder="Paste a target job description here (e.g., Looking for Python, PyTorch, SQL, Docker, FastAPI...)..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
              />
            </div>
          </form>
        </CardContent>
      </Card>

      {result && (
        <div className="space-y-6">
          {/* Score & Breakdown */}
          <div className="grid gap-6 lg:grid-cols-12">
            <Card className="lg:col-span-4 border-primary/25 bg-primary/5">
              <CardHeader>
                <CardDescription>Overall ATS Score</CardDescription>
                <CardTitle className="text-5xl font-extrabold text-primary">
                  {result.ats_score}
                  <span className="text-xl text-muted-foreground font-medium"> / 100</span>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-sm text-muted-foreground">{result.summary_feedback}</p>
                {result.saved_to_profile && (
                  <Badge variant="success" className="gap-1">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Synced to Student Profile
                  </Badge>
                )}
                <div className="pt-2">
                  <Link href="/careers">
                    <Button size="sm" className="w-full">
                      View Career Recommendations
                      <ArrowRight className="h-4 w-4" />
                    </Button>
                  </Link>
                </div>
              </CardContent>
            </Card>

            <Card className="lg:col-span-8">
              <CardHeader>
                <CardTitle className="text-base">Transparent ATS Score Breakdown</CardTitle>
                <CardDescription>Computed across Keywords, Formatting, Sections & Quantified Impact.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {[
                  { label: "Role Keyword Match", val: result.breakdown.keywords, max: 30 },
                  { label: "Formatting & Contact Hygiene", val: result.breakdown.formatting, max: 20 },
                  { label: "Core Resume Sections", val: result.breakdown.sections, max: 25 },
                  { label: "Quantified Achievements & Action Verbs", val: result.breakdown.quantified_achievements, max: 25 },
                ].map((item) => (
                  <div key={item.label} className="space-y-1">
                    <div className="flex justify-between text-sm">
                      <span className="font-medium">{item.label}</span>
                      <span className="font-semibold">
                        {item.val} / {item.max}
                      </span>
                    </div>
                    <Progress value={(item.val / item.max) * 100} />
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>

          {typeof result.jd_match_pct === "number" && (
            <Card className="border-primary/30 bg-primary/5">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">Job Description Match Score</CardTitle>
                  <Badge variant="default" className="text-sm">
                    {result.jd_match_pct}% Match
                  </Badge>
                </div>
                <CardDescription>
                  Comparison against the pasted job description.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                <Progress value={result.jd_match_pct} />
                {result.jd_missing_skills && result.jd_missing_skills.length > 0 && (
                  <div className="flex flex-wrap items-center gap-1.5 pt-1">
                    <span className="text-xs font-medium text-muted-foreground">Missing from JD:</span>
                    {result.jd_missing_skills.map((s) => (
                      <Badge key={s} variant="warning">
                        + {s}
                      </Badge>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Skills Match & Gaps */}
          <div className="grid gap-6 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-500" />
                  Extracted & Matched Skills ({result.extracted_skills.length})
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex flex-wrap gap-1.5">
                  {result.extracted_skills.map((s) => (
                    <Badge
                      key={s}
                      variant={result.matched_skills.includes(s) ? "success" : "secondary"}
                    >
                      {s}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <XCircle className="h-4 w-4 text-amber-500" />
                  Missing Skills for {result.target_role}
                </CardTitle>
              </CardHeader>
              <CardContent>
                {result.missing_skills.length === 0 ? (
                  <p className="text-sm text-emerald-600 font-medium">
                    Great coverage! You match all core skills for this role.
                  </p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {result.missing_skills.map((s) => (
                      <Badge key={s} variant="warning">
                        + {s}
                      </Badge>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {typeof result.jd_match_pct === "number" && (
            <Card className="border-primary/30 bg-primary/5">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-base">Job Description Match Score</CardTitle>
                  <Badge variant="default" className="text-sm">
                    {result.jd_match_pct}% Match
                  </Badge>
                </div>
                <CardDescription>
                  Comparison against the pasted job description.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-2">
                <Progress value={result.jd_match_pct} />
                {result.jd_missing_skills && result.jd_missing_skills.length > 0 && (
                  <div className="flex flex-wrap items-center gap-1.5 pt-1">
                    <span className="text-xs font-medium text-muted-foreground">Missing from JD:</span>
                    {result.jd_missing_skills.map((s) => (
                      <Badge key={s} variant="warning">
                        + {s}
                      </Badge>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Bullet Point Rewrites */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-primary" />
                AI-Enhanced Bullet Rewrites
              </CardTitle>
              <CardDescription>Stronger action verbs and quantified impact for higher recruiter conversion.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {result.bullet_rewrites.map((b, i) => (
                <div key={i} className="rounded-xl border p-4 space-y-2 bg-secondary/30">
                  <p className="text-xs text-muted-foreground line-through">Original: {b.original}</p>
                  <p className="text-sm font-medium text-emerald-700 dark:text-emerald-300">
                    Improved: {b.improved}
                  </p>
                  <p className="text-xs text-muted-foreground">Why: {b.reason}</p>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Extracted Sections */}
          <div className="grid gap-4 md:grid-cols-3">
            {[
              { title: "Education", items: result.education },
              { title: "Projects", items: result.projects },
              { title: "Experience", items: result.experience },
            ].map((sec) => (
              <Card key={sec.title}>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">{sec.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-1.5 text-xs text-muted-foreground list-disc pl-4">
                    {sec.items.length > 0 ? (
                      sec.items.map((x, idx) => <li key={idx}>{x}</li>)
                    ) : (
                      <li>No explicit entries detected</li>
                    )}
                  </ul>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
