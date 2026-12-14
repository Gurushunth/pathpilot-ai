"use client";

import Link from "next/link";
import {
  ArrowRight,
  Bot,
  Briefcase,
  CheckCircle2,
  FileSearch,
  GraduationCap,
  LayoutDashboard,
  LineChart,
  Map,
  MessageSquareCode,
  Sparkles,
  Users,
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/lib/auth-context";

const JOURNEY_STEPS = [
  {
    step: "01",
    title: "AI Admission Assistant",
    desc: "TF-IDF grounded Q&A on SVCITM courses, fees, eligibility, deadlines, and a lead-capture application form.",
    href: "/admission",
    icon: Bot,
    tag: "TF-IDF + Gemini",
  },
  {
    step: "02",
    title: "Smart Student Management",
    desc: "Role-based Admin & Student workspaces with CRUD, analytics charts, filters, and bulk CSV import.",
    href: "/management",
    icon: Users,
    tag: "Admin & Student",
  },
  {
    step: "03",
    title: "Performance Prediction",
    desc: "Scikit-learn ensemble trained on 1,500 rows with at-risk flagging, factor contributions, and 3 AI tips.",
    href: "/performance",
    icon: LineChart,
    tag: "ML + Explainability",
  },
  {
    step: "04",
    title: "AI Resume Analyzer",
    desc: "PDF/DOCX parsing, transparent 0-100 ATS breakdown, skill gap check, bullet rewrites, and profile sync.",
    href: "/resume",
    icon: FileSearch,
    tag: "ATS Intelligence",
  },
  {
    step: "05",
    title: "Career Recommendations",
    desc: "TF-IDF cosine similarity ranking across 32 careers with salary, outlook, skill gaps, and target lock.",
    href: "/careers",
    icon: Briefcase,
    tag: "32+ Careers",
  },
  {
    step: "06",
    title: "Personalized Learning Path",
    desc: "Structured week-by-week roadmap with mini-projects, free resources, and interactive progress tracking.",
    href: "/learning",
    icon: Map,
    tag: "Structured Roadmap",
  },
  {
    step: "07",
    title: "AI Mock Interview",
    desc: "Role-tailored Technical, HR & Behavioral rounds scored on Clarity, Correctness & Depth with model answers.",
    href: "/interview",
    icon: MessageSquareCode,
    tag: "Readiness Boost",
  },
];

export default function HomePage() {
  const { user } = useAuth();

  return (
    <div className="space-y-8">
      {/* Hero Banner */}
      <section className="relative overflow-hidden rounded-2xl border bg-gradient-to-br from-primary/10 via-card to-emerald-500/10 p-6 sm:p-10">
        <div className="max-w-3xl space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="default" className="gap-1">
              <Sparkles className="h-3 w-3" />
              SVC Buildathon 2026 • Problem Statement 01
            </Badge>
            <Badge variant="outline">Unified Student Profile Architecture</Badge>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
            PathPilot AI: From First Inquiry to Career Readiness
          </h1>
          <p className="text-base sm:text-lg text-muted-foreground leading-relaxed">
            One connected AI education & career intelligence platform. Your{" "}
            <span className="font-semibold text-foreground">Unified Student Profile</span>{" "}
            links resume skills, academic ML predictions, career fit, weekly learning roadmaps,
            and mock interview scores into a live{" "}
            <span className="font-semibold text-primary">Career Readiness Score</span>.
          </p>

          <div className="flex flex-wrap gap-3 pt-2">
            <Link href="/admission">
              <Button size="lg">
                Start with Admission Assistant
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            {user ? (
              <Link href="/dashboard">
                <Button variant="outline" size="lg">
                  <LayoutDashboard className="h-4 w-4" />
                  Open My Dashboard
                </Button>
              </Link>
            ) : (
              <Link href="/login">
                <Button variant="outline" size="lg">
                  <GraduationCap className="h-4 w-4" />
                  Demo Login (Student / Admin)
                </Button>
              </Link>
            )}
          </div>
        </div>
      </section>

      {/* Integration Flow Banner */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base flex items-center gap-2">
            <CheckCircle2 className="h-5 w-5 text-emerald-500" />
            End-to-End Unified Pipeline
          </CardTitle>
          <CardDescription>
            Every module reads from and writes back to the Student Profile in real time.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap items-center gap-2 text-xs sm:text-sm font-medium">
            {[
              "Admission Inquiry",
              "Student Profile & Marks",
              "ML Risk Prediction",
              "Resume Skills & ATS",
              "Career Match (TF-IDF)",
              "Weekly Learning Path",
              "Tailored Mock Interview",
              "Career Readiness Score",
            ].map((node, i, arr) => (
              <div key={node} className="flex items-center gap-2">
                <span className="rounded-lg border bg-secondary/70 px-3 py-1.5">
                  {node}
                </span>
                {i < arr.length - 1 && (
                  <ArrowRight className="h-4 w-4 text-muted-foreground shrink-0" />
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* 7 Modules Grid */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold tracking-tight">Platform Modules</h2>
          <span className="text-xs text-muted-foreground">7 Integrated AI & ML Workflows</span>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {JOURNEY_STEPS.map((mod) => {
            const Icon = mod.icon;
            return (
              <Link key={mod.href} href={mod.href} className="group">
                <Card className="h-full transition-all hover:border-primary/50 hover:shadow-md">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary/10 text-primary group-hover:bg-primary group-hover:text-primary-foreground transition-colors">
                        <Icon className="h-5 w-5" />
                      </div>
                      <Badge variant="secondary">{mod.tag}</Badge>
                    </div>
                    <CardTitle className="pt-3 text-base flex items-center justify-between">
                      <span>
                        {mod.step}. {mod.title}
                      </span>
                      <ArrowRight className="h-4 w-4 text-muted-foreground group-hover:translate-x-0.5 transition-transform" />
                    </CardTitle>
                    <CardDescription className="text-sm">{mod.desc}</CardDescription>
                  </CardHeader>
                </Card>
              </Link>
            );
          })}
        </div>
      </section>
    </div>
  );
}
