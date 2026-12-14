"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Award,
  BookOpen,
  Briefcase,
  FileSearch,
  Loader2,
  Map,
  MessageSquareCode,
  Plus,
  Sparkles,
  TrendingUp,
  X,
} from "lucide-react";
import {
  PolarAngleAxis,
  RadialBar,
  RadialBarChart,
  ResponsiveContainer,
} from "recharts";
import { apiFetch, StudentProfileOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";

export default function StudentDashboardPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();
  const [profile, setProfile] = useState<StudentProfileOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [newSkill, setNewSkill] = useState("");
  const [newInterest, setNewInterest] = useState("");
  const [saving, setSaving] = useState(false);

  const loadProfile = async () => {
    try {
      const data = await apiFetch<StudentProfileOut>("/api/students/me");
      setProfile(data);
    } catch (err) {
      toast({
        title: "Could not load Student Profile",
        description: err instanceof Error ? err.message : "Sign in to view your dashboard.",
        variant: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!authLoading && user) {
      loadProfile();
    } else if (!authLoading && !user) {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user]);

  const updateSkillsOrInterests = async (patch: {
    skills?: string[];
    interests?: string[];
  }) => {
    if (!profile) return;
    setSaving(true);
    try {
      const updated = await apiFetch<StudentProfileOut>("/api/students/me", {
        method: "PATCH",
        body: JSON.stringify(patch),
      });
      setProfile(updated);
      toast({ title: "Student Profile updated", variant: "success" });
    } catch (err) {
      toast({
        title: "Update failed",
        description: err instanceof Error ? err.message : "Error saving profile",
        variant: "error",
      });
    } finally {
      setSaving(false);
    }
  };

  if (authLoading || loading) {
    return (
      <div className="flex items-center justify-center py-24 text-muted-foreground gap-2">
        <Loader2 className="h-5 w-5 animate-spin" />
        Loading Unified Student Profile...
      </div>
    );
  }

  if (!user) {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Sign in to view your Student Dashboard</CardTitle>
          <CardDescription>
            Your unified Student Profile connects marks, resume ATS score, target career, learning roadmap, and mock interviews.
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

  if (!profile) return null;

  const readiness = profile.readiness;
  const gaugeData = [
    {
      name: "Readiness",
      value: readiness?.overall_score ?? 0,
      fill: "hsl(var(--primary))",
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="default">Unified Student Profile</Badge>
            <Badge variant="outline">{profile.roll_number}</Badge>
            {profile.at_risk && <Badge variant="destructive">Academic At-Risk Flag</Badge>}
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold mt-2">
            Welcome back, {profile.full_name}
          </h1>
          <p className="text-sm text-muted-foreground">
            {profile.department} • Semester {profile.semester} • Target Career:{" "}
            <span className="font-semibold text-foreground">
              {profile.target_career || "Not selected yet"}
            </span>
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Link href="/resume">
            <Button variant="outline" size="sm">
              <FileSearch className="h-4 w-4" />
              Analyze Resume
            </Button>
          </Link>
          <Link href="/interview">
            <Button size="sm">
              <MessageSquareCode className="h-4 w-4" />
              Mock Interview
            </Button>
          </Link>
        </div>
      </div>

      {/* Career Readiness Score Hero + 4 Pillars */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5 border-primary/25 bg-gradient-to-br from-primary/5 via-card to-card">
          <CardHeader className="pb-2">
            <CardTitle className="text-base flex items-center gap-2">
              <Award className="h-5 w-5 text-primary" />
              Career Readiness Score
            </CardTitle>
            <CardDescription>
              Composite index combining Resume ATS, Skill Coverage, Learning Progress & Interviews.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col items-center">
            <div className="relative h-48 w-full max-w-[240px]">
              <ResponsiveContainer width="100%" height="100%">
                <RadialBarChart
                  innerRadius="72%"
                  outerRadius="100%"
                  data={gaugeData}
                  startAngle={180}
                  endAngle={0}
                  barSize={18}
                >
                  <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
                  <RadialBar background dataKey="value" cornerRadius={10} />
                </RadialBarChart>
              </ResponsiveContainer>
              <div className="absolute inset-0 flex flex-col items-center justify-center pt-6">
                <span className="text-4xl font-extrabold text-primary">
                  {readiness?.overall_score ?? 0}%
                </span>
                <span className="text-xs text-muted-foreground">Readiness Index</span>
              </div>
            </div>

            {readiness?.next_action && (
              <div className="w-full rounded-xl border bg-secondary/60 p-3 text-xs flex items-start gap-2">
                <Sparkles className="h-4 w-4 text-primary shrink-0 mt-0.5" />
                <div>
                  <span className="font-semibold">Next Best Action: </span>
                  <span className="text-muted-foreground">{readiness.next_action}</span>
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle className="text-base">Readiness Pillar Breakdown (25% each)</CardTitle>
            <CardDescription>
              Every action across PathPilot modules updates these scores automatically.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {[
              {
                label: "Resume ATS Score",
                value: readiness?.resume_component ?? 0,
                href: "/resume",
                icon: FileSearch,
              },
              {
                label: "Target Career Skill Coverage",
                value: readiness?.skill_coverage_component ?? 0,
                href: "/careers",
                icon: Briefcase,
              },
              {
                label: "Learning Path Progress",
                value: readiness?.learning_progress_component ?? 0,
                href: "/learning",
                icon: Map,
              },
              {
                label: "Mock Interview Performance",
                value: readiness?.interview_component ?? 0,
                href: "/interview",
                icon: MessageSquareCode,
              },
            ].map((p) => {
              const Icon = p.icon;
              return (
                <div key={p.label} className="space-y-1.5">
                  <div className="flex items-center justify-between text-sm">
                    <Link href={p.href} className="flex items-center gap-2 font-medium hover:text-primary">
                      <Icon className="h-4 w-4 text-primary" />
                      {p.label}
                    </Link>
                    <span className="font-semibold">{p.value}%</span>
                  </div>
                  <Progress value={p.value} />
                </div>
              );
            })}
          </CardContent>
        </Card>
      </div>

      {/* Academic KPIs */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Current CGPA</CardDescription>
            <CardTitle className="text-2xl">{profile.cgpa.toFixed(2)} / 10</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Attendance</CardDescription>
            <CardTitle className="text-2xl">{profile.attendance_pct.toFixed(1)}%</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Predicted Grade (ML)</CardDescription>
            <CardTitle className="text-2xl flex items-center gap-2">
              {profile.predicted_grade || "N/A"}
              <Link href="/performance" className="text-xs font-normal text-primary hover:underline flex items-center gap-0.5">
                Run <ArrowRight className="h-3 w-3" />
              </Link>
            </CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardDescription>Study Hours / Week</CardDescription>
            <CardTitle className="text-2xl flex items-center gap-2">
              {profile.study_hours} hrs
              <TrendingUp className="h-4 w-4 text-emerald-500" />
            </CardTitle>
          </CardHeader>
        </Card>
      </div>

      {/* Skills & Interests + Courses */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="text-base">Profile Skills & Interests</CardTitle>
            <CardDescription>
              Auto-populated by AI Resume Analyzer and used by Career & Interview engines.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-5">
            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase text-muted-foreground">Skills ({profile.skills.length})</p>
              <div className="flex flex-wrap gap-1.5">
                {profile.skills.map((s) => (
                  <Badge key={s} variant="default" className="gap-1 pr-1.5">
                    {s}
                    <button
                      type="button"
                      disabled={saving}
                      onClick={() =>
                        updateSkillsOrInterests({
                          skills: profile.skills.filter((x) => x !== s),
                        })
                      }
                      aria-label={`Remove ${s}`}
                    >
                      <X className="h-3 w-3 opacity-70 hover:opacity-100" />
                    </button>
                  </Badge>
                ))}
              </div>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const val = newSkill.trim();
                  if (!val || profile.skills.includes(val)) return;
                  setNewSkill("");
                  updateSkillsOrInterests({ skills: [...profile.skills, val] });
                }}
                className="flex gap-2 pt-1"
              >
                <Input
                  placeholder="Add skill (e.g. PyTorch)"
                  value={newSkill}
                  onChange={(e) => setNewSkill(e.target.value)}
                  className="h-9"
                />
                <Button type="submit" size="sm" variant="secondary" disabled={saving}>
                  <Plus className="h-4 w-4" />
                </Button>
              </form>
            </div>

            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase text-muted-foreground">Career Interests</p>
              <div className="flex flex-wrap gap-1.5">
                {profile.interests.map((intr) => (
                  <Badge key={intr} variant="secondary" className="gap-1 pr-1.5">
                    {intr}
                    <button
                      type="button"
                      disabled={saving}
                      onClick={() =>
                        updateSkillsOrInterests({
                          interests: profile.interests.filter((x) => x !== intr),
                        })
                      }
                      aria-label={`Remove ${intr}`}
                    >
                      <X className="h-3 w-3 opacity-70 hover:opacity-100" />
                    </button>
                  </Badge>
                ))}
              </div>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  const val = newInterest.trim();
                  if (!val || profile.interests.includes(val)) return;
                  setNewInterest("");
                  updateSkillsOrInterests({ interests: [...profile.interests, val] });
                }}
                className="flex gap-2 pt-1"
              >
                <Input
                  placeholder="Add interest (e.g. Cloud AI)"
                  value={newInterest}
                  onChange={(e) => setNewInterest(e.target.value)}
                  className="h-9"
                />
                <Button type="submit" size="sm" variant="secondary" disabled={saving}>
                  <Plus className="h-4 w-4" />
                </Button>
              </form>
            </div>
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle className="text-base flex items-center gap-2">
              <BookOpen className="h-4 w-4 text-primary" />
              Enrolled Courses & Marks
            </CardTitle>
            <CardDescription>Live records managed via Smart Student Management.</CardDescription>
          </CardHeader>
          <CardContent>
            {profile.enrollments.length === 0 ? (
              <p className="text-sm text-muted-foreground py-6 text-center">
                No courses enrolled yet.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left text-xs text-muted-foreground">
                      <th className="pb-2 pr-3">Code</th>
                      <th className="pb-2 pr-3">Course</th>
                      <th className="pb-2 pr-3">Marks</th>
                      <th className="pb-2 pr-3">Attendance</th>
                      <th className="pb-2">Grade</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y">
                    {profile.enrollments.map((e) => (
                      <tr key={e.id}>
                        <td className="py-2.5 pr-3 font-mono text-xs">{e.course_code}</td>
                        <td className="py-2.5 pr-3 font-medium">{e.course_name}</td>
                        <td className="py-2.5 pr-3">{e.marks.toFixed(1)}%</td>
                        <td className="py-2.5 pr-3">{e.attendance_pct.toFixed(1)}%</td>
                        <td className="py-2.5">
                          <Badge variant={e.grade === "F" ? "destructive" : "success"}>
                            {e.grade}
                          </Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
