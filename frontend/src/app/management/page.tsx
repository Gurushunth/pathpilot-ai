"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  BookOpen,
  Download,
  Loader2,
  Plus,
  Search,
  Trash2,
  Upload,
  Users,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { API_BASE, apiFetch, StudentProfileOut } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

interface OverviewData {
  total_students: number;
  total_courses: number;
  total_enrollments: number;
  avg_cgpa: number;
  avg_attendance_pct: number;
  at_risk_count: number;
  department_chart: { department: string; students: number }[];
  grade_chart: { grade: string; count: number }[];
  attendance_chart: { range: string; count: number }[];
}

interface CourseItem {
  id: number;
  code: string;
  name: string;
  department: string;
  semester: number;
  credits: number;
  instructor: string;
}

interface LeadItem {
  id: number;
  application_ref: string;
  full_name: string;
  email: string;
  phone: string;
  program_interest: string;
  score_pct: number;
  status: string;
}

export default function ManagementPage() {
  const { user, loading: authLoading } = useAuth();
  const { toast } = useToast();

  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [students, setStudents] = useState<StudentProfileOut[]>([]);
  const [courses, setCourses] = useState<CourseItem[]>([]);
  const [leads, setLeads] = useState<LeadItem[]>([]);
  const [loading, setLoading] = useState(true);

  const [deptFilter, setDeptFilter] = useState("All");
  const [search, setSearch] = useState("");
  const [tab, setTab] = useState<"students" | "courses" | "leads">("students");

  // Add student state
  const [newName, setNewName] = useState("");
  const [newEmail, setNewEmail] = useState("");
  const [newRoll, setNewRoll] = useState("");
  const [newDept, setNewDept] = useState("Computer Science");
  const [newSem, setNewSem] = useState("6");
  const [newCgpa, setNewCgpa] = useState("8.0");
  const [newAtt, setNewAtt] = useState("85");
  const [creating, setCreating] = useState(false);

  // Add course state
  const [cCode, setCCode] = useState("");
  const [cName, setCName] = useState("");
  const [cDept, setCDept] = useState("Computer Science");
  const [cInst, setCInst] = useState("Dr. Faculty");

  const [importingCsv, setImportingCsv] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (deptFilter !== "All") params.set("department", deptFilter);
      if (search.trim()) params.set("search", search.trim());

      const [ov, st, co, ld] = await Promise.all([
        apiFetch<OverviewData>("/api/management/overview"),
        apiFetch<StudentProfileOut[]>(`/api/management/students?${params.toString()}`),
        apiFetch<CourseItem[]>("/api/management/courses"),
        apiFetch<LeadItem[]>("/api/admission/leads"),
      ]);
      setOverview(ov);
      setStudents(st);
      setCourses(co);
      setLeads(ld);
    } catch (err) {
      toast({
        title: "Failed to load management data",
        description: err instanceof Error ? err.message : "Check permissions.",
        variant: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!authLoading && user?.role === "admin") {
      loadAll();
    } else if (!authLoading) {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [authLoading, user, deptFilter]);

  const handleCreateStudent = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      await apiFetch("/api/management/students", {
        method: "POST",
        body: JSON.stringify({
          full_name: newName,
          email: newEmail,
          roll_number: newRoll,
          department: newDept,
          semester: Number(newSem),
          cgpa: Number(newCgpa),
          attendance_pct: Number(newAtt),
        }),
      });
      toast({ title: "Student added", variant: "success" });
      setNewName("");
      setNewEmail("");
      setNewRoll("");
      await loadAll();
    } catch (err) {
      toast({
        title: "Could not create student",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteStudent = async (id: number) => {
    try {
      await apiFetch(`/api/management/students/${id}`, { method: "DELETE" });
      toast({ title: "Student removed", variant: "info" });
      await loadAll();
    } catch (err) {
      toast({
        title: "Delete failed",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    }
  };

  const handleCreateCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/management/courses", {
        method: "POST",
        body: JSON.stringify({
          code: cCode,
          name: cName,
          department: cDept,
          instructor: cInst,
        }),
      });
      toast({ title: "Course created", variant: "success" });
      setCCode("");
      setCName("");
      await loadAll();
    } catch (err) {
      toast({
        title: "Course creation failed",
        description: err instanceof Error ? err.message : "Error",
        variant: "error",
      });
    }
  };

  const handleCsvUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImportingCsv(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      const res = await apiFetch<{ created: number; updated: number; errors: string[] }>(
        "/api/management/import-csv",
        { method: "POST", body: fd }
      );
      toast({
        title: "CSV Import Complete",
        description: `Created ${res.created}, Updated ${res.updated}`,
        variant: "success",
      });
      await loadAll();
    } catch (err) {
      toast({
        title: "CSV import failed",
        description: err instanceof Error ? err.message : "Invalid CSV",
        variant: "error",
      });
    } finally {
      setImportingCsv(false);
      e.target.value = "";
    }
  };

  if (authLoading || loading) {
    return (
      <div className="flex items-center justify-center py-24 text-muted-foreground gap-2">
        <Loader2 className="h-5 w-5 animate-spin" />
        Loading Smart Student Management...
      </div>
    );
  }

  if (!user || user.role !== "admin") {
    return (
      <Card className="max-w-lg mx-auto mt-10 text-center">
        <CardHeader>
          <CardTitle>Admin Access Console</CardTitle>
          <CardDescription>
            {user
              ? `You are signed in as a Student (${user.email}). Students use the Personal Dashboard, while Administrators manage class-wide records and CSV imports here.`
              : "Sign in with the Demo Admin account (admin@pathpilot.edu / admin123) to view class-wide analytics, student CRUD, and CSV import."}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex justify-center gap-3">
          <Link href="/login">
            <Button>Sign in as Admin</Button>
          </Link>
          {user && (
            <Link href="/dashboard">
              <Button variant="outline">Go to Student Dashboard</Button>
            </Link>
          )}
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="warning">Module 2 • Admin Console</Badge>
            <Badge variant="outline">CRUD + Analytics + CSV Bulk Import</Badge>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold mt-2">Smart Student Management</h1>
          <p className="text-sm text-muted-foreground">
            Class-wide academic overview, student/course CRUD, marks & attendance tracking, and CSV import.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <a href={`${API_BASE}/api/management/csv-template`} download>
            <Button variant="outline" size="sm">
              <Download className="h-4 w-4" />
              CSV Template
            </Button>
          </a>
          <label className="cursor-pointer">
            <input type="file" accept=".csv" className="hidden" onChange={handleCsvUpload} />
            <span className="inline-flex h-8 items-center gap-2 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground shadow-sm hover:bg-primary/90">
              {importingCsv ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Upload className="h-3.5 w-3.5" />}
              Import CSV
            </span>
          </label>
        </div>
      </div>

      {/* KPIs */}
      {overview && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Total Students</CardDescription>
              <CardTitle className="text-2xl flex items-center gap-2">
                <Users className="h-5 w-5 text-primary" />
                {overview.total_students}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Active Courses</CardDescription>
              <CardTitle className="text-2xl flex items-center gap-2">
                <BookOpen className="h-5 w-5 text-emerald-500" />
                {overview.total_courses}
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Cohort Avg CGPA / Attendance</CardDescription>
              <CardTitle className="text-2xl">
                {overview.avg_cgpa} • {overview.avg_attendance_pct}%
              </CardTitle>
            </CardHeader>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>At-Risk Students</CardDescription>
              <CardTitle className="text-2xl flex items-center gap-2 text-amber-600">
                <AlertTriangle className="h-5 w-5" />
                {overview.at_risk_count}
              </CardTitle>
            </CardHeader>
          </Card>
        </div>
      )}

      {/* Charts */}
      {overview && (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Students by Department</CardTitle>
            </CardHeader>
            <CardContent className="h-[250px] min-w-0">
              <ResponsiveContainer width="100%" height={230}>
                <BarChart data={overview.department_chart} margin={{ top: 10, right: 16, left: 0, bottom: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                  <XAxis
                    dataKey="department"
                    interval={0}
                    tick={{ fontSize: 11 }}
                    tickFormatter={(v: string) =>
                      v.replace("Computer Science", "CSE")
                        .replace("AI & Data Science", "AI & DS")
                        .replace("Electronics & Comm.", "ECE")
                        .replace("Mechanical & Robotics", "Mech")
                    }
                  />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="students" fill="hsl(var(--primary))" radius={[6, 6, 0, 0]} isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Enrollment Grade Distribution</CardTitle>
            </CardHeader>
            <CardContent className="h-[250px] min-w-0">
              <ResponsiveContainer width="100%" height={230}>
                <BarChart data={overview.grade_chart} margin={{ top: 10, right: 16, left: 0, bottom: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                  <XAxis dataKey="grade" interval={0} tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#10b981" radius={[6, 6, 0, 0]} isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-2 border-b pb-2">
        <Button
          size="sm"
          variant={tab === "students" ? "default" : "ghost"}
          onClick={() => setTab("students")}
        >
          Students ({students.length})
        </Button>
        <Button
          size="sm"
          variant={tab === "courses" ? "default" : "ghost"}
          onClick={() => setTab("courses")}
        >
          Courses ({courses.length})
        </Button>
        <Button
          size="sm"
          variant={tab === "leads" ? "default" : "ghost"}
          onClick={() => setTab("leads")}
        >
          Admission Leads ({leads.length})
        </Button>
      </div>

      {tab === "students" && (
        <div className="space-y-6">
          {/* Filters + Quick Add */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Filter & Add Student</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex flex-wrap gap-3">
                <select
                  className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                  value={deptFilter}
                  onChange={(e) => setDeptFilter(e.target.value)}
                >
                  <option value="All">All Departments</option>
                  <option value="Computer Science">Computer Science</option>
                  <option value="AI & Data Science">AI & Data Science</option>
                  <option value="Electronics & Comm.">Electronics & Comm.</option>
                  <option value="Mechanical & Robotics">Mechanical & Robotics</option>
                </select>
                <div className="flex flex-1 min-w-[220px] gap-2">
                  <Input
                    placeholder="Search by name, roll number, or email..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                  />
                  <Button variant="secondary" onClick={loadAll}>
                    <Search className="h-4 w-4" />
                  </Button>
                </div>
              </div>

              <form onSubmit={handleCreateStudent} className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4 pt-2 border-t">
                <Input placeholder="Full Name" required value={newName} onChange={(e) => setNewName(e.target.value)} />
                <Input placeholder="Email" type="email" required value={newEmail} onChange={(e) => setNewEmail(e.target.value)} />
                <Input placeholder="Roll (SVC26-301)" required value={newRoll} onChange={(e) => setNewRoll(e.target.value)} />
                <Input placeholder="Department" required value={newDept} onChange={(e) => setNewDept(e.target.value)} />
                <Input placeholder="Sem" type="number" min={1} max={8} value={newSem} onChange={(e) => setNewSem(e.target.value)} />
                <Input placeholder="CGPA" type="number" step="0.1" value={newCgpa} onChange={(e) => setNewCgpa(e.target.value)} />
                <Input placeholder="Attendance %" type="number" step="1" value={newAtt} onChange={(e) => setNewAtt(e.target.value)} />
                <Button type="submit" disabled={creating}>
                  <Plus className="h-4 w-4" />
                  Add Student
                </Button>
              </form>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-5 overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-xs text-muted-foreground">
                    <th className="pb-2 pr-3">Roll No</th>
                    <th className="pb-2 pr-3">Student</th>
                    <th className="pb-2 pr-3">Department</th>
                    <th className="pb-2 pr-3">Sem</th>
                    <th className="pb-2 pr-3">CGPA</th>
                    <th className="pb-2 pr-3">Attendance</th>
                    <th className="pb-2 pr-3">Target Career</th>
                    <th className="pb-2 pr-3">Status</th>
                    <th className="pb-2">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {students.map((s) => (
                    <tr key={s.id}>
                      <td className="py-2.5 pr-3 font-mono text-xs">{s.roll_number}</td>
                      <td className="py-2.5 pr-3">
                        <p className="font-medium">{s.full_name}</p>
                        <p className="text-xs text-muted-foreground">{s.email}</p>
                      </td>
                      <td className="py-2.5 pr-3">{s.department}</td>
                      <td className="py-2.5 pr-3">{s.semester}</td>
                      <td className="py-2.5 pr-3 font-semibold">{s.cgpa.toFixed(2)}</td>
                      <td className="py-2.5 pr-3">{s.attendance_pct.toFixed(1)}%</td>
                      <td className="py-2.5 pr-3 text-xs">{s.target_career || "—"}</td>
                      <td className="py-2.5 pr-3">
                        <Badge variant={s.at_risk ? "destructive" : "success"}>
                          {s.at_risk ? "At-Risk" : "On Track"}
                        </Badge>
                      </td>
                      <td className="py-2.5">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => handleDeleteStudent(s.id)}
                          aria-label="Delete student"
                        >
                          <Trash2 className="h-4 w-4 text-destructive" />
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        </div>
      )}

      {tab === "courses" && (
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Add Course</CardTitle>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreateCourse} className="grid gap-3 sm:grid-cols-5">
                <Input placeholder="Code (CS701)" required value={cCode} onChange={(e) => setCCode(e.target.value)} />
                <Input placeholder="Course Title" required value={cName} onChange={(e) => setCName(e.target.value)} />
                <Input placeholder="Department" required value={cDept} onChange={(e) => setCDept(e.target.value)} />
                <Input placeholder="Instructor" required value={cInst} onChange={(e) => setCInst(e.target.value)} />
                <Button type="submit">
                  <Plus className="h-4 w-4" />
                  Create Course
                </Button>
              </form>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-5 overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-xs text-muted-foreground">
                    <th className="pb-2 pr-3">Code</th>
                    <th className="pb-2 pr-3">Name</th>
                    <th className="pb-2 pr-3">Department</th>
                    <th className="pb-2 pr-3">Sem</th>
                    <th className="pb-2 pr-3">Credits</th>
                    <th className="pb-2">Instructor</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {courses.map((c) => (
                    <tr key={c.id}>
                      <td className="py-2.5 pr-3 font-mono text-xs">{c.code}</td>
                      <td className="py-2.5 pr-3 font-medium">{c.name}</td>
                      <td className="py-2.5 pr-3">{c.department}</td>
                      <td className="py-2.5 pr-3">{c.semester}</td>
                      <td className="py-2.5 pr-3">{c.credits}</td>
                      <td className="py-2.5">{c.instructor}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        </div>
      )}

      {tab === "leads" && (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Captured Admission Leads</CardTitle>
            <CardDescription>Prospective applicants submitted via Module 1.</CardDescription>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b text-left text-xs text-muted-foreground">
                  <th className="pb-2 pr-3">Ref ID</th>
                  <th className="pb-2 pr-3">Applicant</th>
                  <th className="pb-2 pr-3">Program Interest</th>
                  <th className="pb-2 pr-3">Score %</th>
                  <th className="pb-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {leads.map((l) => (
                  <tr key={l.id}>
                    <td className="py-2.5 pr-3 font-mono text-xs">{l.application_ref}</td>
                    <td className="py-2.5 pr-3">
                      <p className="font-medium">{l.full_name}</p>
                      <p className="text-xs text-muted-foreground">
                        {l.email} • {l.phone}
                      </p>
                    </td>
                    <td className="py-2.5 pr-3">{l.program_interest}</td>
                    <td className="py-2.5 pr-3 font-semibold">{l.score_pct}%</td>
                    <td className="py-2.5">
                      <Badge variant="default">{l.status}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
