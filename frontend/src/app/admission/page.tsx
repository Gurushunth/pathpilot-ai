"use client";

import { useEffect, useState } from "react";
import { Bot, CheckCircle2, FileCheck2, Loader2, Send, Sparkles } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

interface SourceItem {
  id: string;
  title: string;
  category: string;
  score: number;
}

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  grounded?: boolean;
  sources?: SourceItem[];
  llm_used?: string;
}

export default function AdmissionPage() {
  const { toast } = useToast();
  const [suggested, setSuggested] = useState<string[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content:
        "Hello! I'm the SVCITM AI Admission Assistant. Ask me anything about B.Tech/PG programs, fees, eligibility, 2026 deadlines, scholarships, hostels, or placements. Every answer is strictly grounded in our official college knowledge base.",
      grounded: true,
    },
  ]);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);

  // Lead-capture application form
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [program, setProgram] = useState("B.Tech Computer Science & Engineering");
  const [qualification, setQualification] = useState("12th Grade PCM");
  const [scorePct, setScorePct] = useState("88");
  const [notes, setNotes] = useState("");
  const [submittingLead, setSubmittingLead] = useState(false);
  const [submittedRef, setSubmittedRef] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<{ suggested_questions: string[] }>("/api/admission/suggested")
      .then((res) => setSuggested(res.suggested_questions))
      .catch(() => {});
  }, []);

  const askQuestion = async (qText: string) => {
    const trimmed = qText.trim();
    if (!trimmed || asking) return;
    setMessages((prev) => [...prev, { role: "user", content: trimmed }]);
    setQuestion("");
    setAsking(true);

    try {
      const res = await apiFetch<{
        answer: string;
        grounded: boolean;
        sources: SourceItem[];
        llm_used: string;
      }>("/api/admission/chat", {
        method: "POST",
        body: JSON.stringify({ question: trimmed }),
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.answer,
          grounded: res.grounded,
          sources: res.sources,
          llm_used: res.llm_used,
        },
      ]);
    } catch (err) {
      toast({
        title: "Admission Assistant error",
        description: err instanceof Error ? err.message : "Could not reach backend.",
        variant: "error",
      });
    } finally {
      setAsking(false);
    }
  };

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmittingLead(true);
    try {
      const res = await apiFetch<{ application_ref: string }>("/api/admission/apply", {
        method: "POST",
        body: JSON.stringify({
          full_name: fullName,
          email,
          phone,
          program_interest: program,
          qualification,
          score_pct: Number(scorePct),
          notes,
        }),
      });
      setSubmittedRef(res.application_ref);
      toast({
        title: "Application lead submitted!",
        description: `Reference ID: ${res.application_ref}`,
        variant: "success",
      });
      setFullName("");
      setEmail("");
      setPhone("");
      setNotes("");
    } catch (err) {
      toast({
        title: "Submission failed",
        description: err instanceof Error ? err.message : "Please check your inputs.",
        variant: "error",
      });
    } finally {
      setSubmittingLead(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-2">
          <Badge variant="default">Module 1</Badge>
          <Badge variant="outline">TF-IDF Retrieval + Grounded Gemini</Badge>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold mt-2">AI Admission Assistant</h1>
        <p className="text-sm text-muted-foreground">
          Grounded strictly in the SVCITM Knowledge Base — refuses hallucinations with &quot;I don&apos;t know&quot; for out-of-scope queries.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Chatbot Column */}
        <Card className="lg:col-span-7 flex flex-col">
          <CardHeader className="border-b">
            <CardTitle className="text-base flex items-center gap-2">
              <Bot className="h-5 w-5 text-primary" />
              SVCITM Admission Advisor
            </CardTitle>
            <CardDescription>
              Ask about courses, tuition fees, eligibility, 2026 deadlines, scholarships, or hostels.
            </CardDescription>
          </CardHeader>

          <CardContent className="flex-1 flex flex-col gap-4 pt-4">
            {/* Suggested Questions */}
            {suggested.length > 0 && (
              <div className="space-y-2">
                <p className="text-xs font-medium text-muted-foreground flex items-center gap-1">
                  <Sparkles className="h-3.5 w-3.5 text-primary" />
                  Suggested questions
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {suggested.map((q) => (
                    <button
                      key={q}
                      type="button"
                      onClick={() => askQuestion(q)}
                      className="rounded-full border bg-secondary/70 px-3 py-1 text-xs hover:bg-primary hover:text-primary-foreground transition-colors text-left"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Chat Transcript */}
            <div className="flex-1 min-h-[340px] max-h-[460px] overflow-y-auto space-y-3 rounded-xl border bg-muted/30 p-4">
              {messages.map((m, idx) => (
                <div
                  key={idx}
                  className={`flex flex-col ${m.role === "user" ? "items-end" : "items-start"}`}
                >
                  <div
                    className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm whitespace-pre-line ${
                      m.role === "user"
                        ? "bg-primary text-primary-foreground"
                        : "bg-card border shadow-xs"
                    }`}
                  >
                    <p>{m.content}</p>
                    {m.role === "assistant" && (m.sources?.length || m.grounded === false) && (
                      <div className="mt-2.5 pt-2 border-t flex flex-wrap items-center gap-1.5">
                        <Badge variant={m.grounded ? "success" : "warning"} className="text-[10px]">
                          {m.grounded ? "KB Grounded" : "Out of KB Scope"}
                        </Badge>
                        {m.sources?.map((s) => (
                          <span
                            key={s.id}
                            className="text-[10px] rounded bg-secondary px-2 py-0.5 text-muted-foreground"
                          >
                            {s.title} ({Math.round(s.score * 100)}%)
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {asking && (
                <div className="flex items-center gap-2 text-xs text-muted-foreground">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Searching knowledge base...
                </div>
              )}
            </div>

            {/* Input Bar */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                askQuestion(question);
              }}
              className="flex gap-2"
            >
              <Input
                placeholder="Ask about fees, eligibility, scholarships, or try an out-of-scope question..."
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                disabled={asking}
              />
              <Button type="submit" disabled={asking || !question.trim()}>
                <Send className="h-4 w-4" />
                Ask
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Start Application Lead Capture Form */}
        <Card className="lg:col-span-5">
          <CardHeader className="border-b">
            <CardTitle className="text-base flex items-center gap-2">
              <FileCheck2 className="h-5 w-5 text-emerald-500" />
              Start Your Application
            </CardTitle>
            <CardDescription>
              Submit an admission inquiry to receive counseling & scholarship eligibility review.
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            {submittedRef ? (
              <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 dark:bg-emerald-950/30 dark:border-emerald-800 p-5 space-y-3 text-center">
                <CheckCircle2 className="h-10 w-10 text-emerald-600 mx-auto" />
                <h3 className="font-semibold text-base">Application Lead Recorded!</h3>
                <p className="text-xs text-muted-foreground">
                  Your Reference ID is{" "}
                  <span className="font-mono font-bold text-foreground">{submittedRef}</span>. An
                  admissions counselor will reach out within 24 hours.
                </p>
                <Button variant="outline" size="sm" onClick={() => setSubmittedRef(null)}>
                  Submit Another Inquiry
                </Button>
              </div>
            ) : (
              <form onSubmit={handleApply} className="space-y-3.5">
                <div className="space-y-1">
                  <label className="text-xs font-medium">Full Name</label>
                  <Input
                    required
                    placeholder="e.g. Riya Deshmukh"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <label className="text-xs font-medium">Email</label>
                    <Input
                      type="email"
                      required
                      placeholder="riya@example.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs font-medium">Phone</label>
                    <Input
                      required
                      placeholder="+91-9876543210"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                    />
                  </div>
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Program of Interest</label>
                  <select
                    className="flex h-10 w-full rounded-lg border border-input bg-background px-3 text-sm"
                    value={program}
                    onChange={(e) => setProgram(e.target.value)}
                  >
                    <option>B.Tech Computer Science & Engineering</option>
                    <option>B.Tech Artificial Intelligence & Machine Learning</option>
                    <option>B.Tech Data Science & Engineering</option>
                    <option>B.Tech Electronics & Communication</option>
                    <option>B.Tech Mechanical & Robotics</option>
                    <option>M.Tech AI & Distributed Systems</option>
                    <option>MBA Technology & Analytics</option>
                  </select>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <label className="text-xs font-medium">Qualification</label>
                    <Input
                      required
                      value={qualification}
                      onChange={(e) => setQualification(e.target.value)}
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-xs font-medium">Aggregate Score (%)</label>
                    <Input
                      type="number"
                      min={0}
                      max={100}
                      step="0.1"
                      required
                      value={scorePct}
                      onChange={(e) => setScorePct(e.target.value)}
                    />
                  </div>
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-medium">Questions / Notes (optional)</label>
                  <Textarea
                    placeholder="Hostel preference, scholarship query, etc."
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                  />
                </div>
                <Button type="submit" className="w-full" disabled={submittingLead}>
                  {submittingLead && <Loader2 className="h-4 w-4 animate-spin" />}
                  Submit Application
                </Button>
              </form>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
