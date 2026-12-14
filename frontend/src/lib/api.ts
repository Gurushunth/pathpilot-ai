export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

export interface UserOut {
  id: number;
  email: string;
  full_name: string;
  role: "admin" | "student";
  student_id?: number | null;
}

export interface ReadinessBreakdown {
  overall_score: number;
  resume_component: number;
  skill_coverage_component: number;
  learning_progress_component: number;
  interview_component: number;
  next_action: string;
}

export interface EnrollmentOut {
  id: number;
  course_id: number;
  course_code: string;
  course_name: string;
  credits: number;
  marks: number;
  attendance_pct: number;
  grade: string;
}

export interface NudgeOut {
  id: number;
  student_id: number;
  message: string;
  sender_name: string;
  created_at: string;
}

export interface PlacementDriveOut {
  id: number;
  company: string;
  role: string;
  min_cgpa: number;
  min_readiness: number;
  required_skills: string[];
  package_lpa: string;
  eligible_count: number;
  eligible_students: string[];
  created_at: string;
}

export interface StudentProfileOut {
  id: number;
  user_id: number;
  full_name: string;
  email: string;
  roll_number: string;
  department: string;
  semester: number;
  cgpa: number;
  attendance_pct: number;
  internal_marks: number;
  assignment_scores: number;
  study_hours: number;
  participation_score: number;
  interests: string[];
  skills: string[];
  verified_skills: string[];
  github_username?: string | null;
  target_career?: string | null;
  resume_filename?: string | null;
  resume_score?: number | null;
  resume_analysis_json?: Record<string, unknown> | null;
  predicted_grade?: string | null;
  at_risk: boolean;
  interview_avg_score?: number | null;
  readiness?: ReadinessBreakdown | null;
  enrollments: EnrollmentOut[];
  nudges: NudgeOut[];
  eligible_drives: PlacementDriveOut[];
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("pathpilot-token");
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) {
        detail = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail);
      }
    } catch {
      // ignore parse errors
    }
    throw new Error(detail);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}
