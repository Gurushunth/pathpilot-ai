"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { GraduationCap, Loader2, ShieldCheck, UserCheck } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { useToast } from "@/components/ToastProvider";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

export default function LoginPage() {
  const router = useRouter();
  const { login, register } = useAuth();
  const { toast } = useToast();

  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("aarav@pathpilot.edu");
  const [password, setPassword] = useState("student123");
  const [fullName, setFullName] = useState("");
  const [department, setDepartment] = useState("Computer Science");
  const [semester, setSemester] = useState(6);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const user =
        mode === "login"
          ? await login(email, password)
          : await register({ email, password, full_name: fullName, department, semester });

      toast({
        title: `Welcome, ${user.full_name}`,
        description: `Signed in as ${user.role.toUpperCase()}`,
        variant: "success",
      });
      router.push(user.role === "admin" ? "/management" : "/dashboard");
    } catch (err) {
      toast({
        title: "Authentication failed",
        description: err instanceof Error ? err.message : "Please verify your credentials.",
        variant: "error",
      });
    } finally {
      setSubmitting(false);
    }
  };

  const quickLogin = async (demoEmail: string, demoPassword: string) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
    setSubmitting(true);
    try {
      const user = await login(demoEmail, demoPassword);
      toast({
        title: `Signed in as ${user.full_name}`,
        description: `Role: ${user.role}`,
        variant: "success",
      });
      router.push(user.role === "admin" ? "/management" : "/dashboard");
    } catch (err) {
      toast({
        title: "Demo login failed",
        description: err instanceof Error ? err.message : "Backend unreachable.",
        variant: "error",
      });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-lg mx-auto py-6 space-y-6">
      <div className="text-center space-y-2">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-primary text-primary-foreground shadow">
          <GraduationCap className="h-6 w-6" />
        </div>
        <h1 className="text-2xl font-bold">Sign in to PathPilot AI</h1>
        <p className="text-sm text-muted-foreground">
          Use one-click demo accounts or sign in with your credentials.
        </p>
      </div>

      {/* One-Click Demo Accounts */}
      <Card className="border-primary/30 bg-primary/5">
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">One-Click Demo Credentials</CardTitle>
          <CardDescription className="text-xs">
            Explore the full student journey or the admin analytics console immediately.
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2">
          <Button
            type="button"
            variant="outline"
            className="h-auto py-3 flex flex-col items-start gap-1 bg-card"
            disabled={submitting}
            onClick={() => quickLogin("aarav@pathpilot.edu", "student123")}
          >
            <span className="flex items-center gap-1.5 font-semibold text-xs">
              <UserCheck className="h-4 w-4 text-primary" />
              Demo Student
              <Badge variant="default" className="ml-1 text-[10px]">Student</Badge>
            </span>
            <span className="text-[11px] text-muted-foreground">aarav@pathpilot.edu / student123</span>
          </Button>

          <Button
            type="button"
            variant="outline"
            className="h-auto py-3 flex flex-col items-start gap-1 bg-card"
            disabled={submitting}
            onClick={() => quickLogin("admin@pathpilot.edu", "admin123")}
          >
            <span className="flex items-center gap-1.5 font-semibold text-xs">
              <ShieldCheck className="h-4 w-4 text-amber-500" />
              Demo Admin
              <Badge variant="warning" className="ml-1 text-[10px]">Admin</Badge>
            </span>
            <span className="text-[11px] text-muted-foreground">admin@pathpilot.edu / admin123</span>
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div className="flex gap-2 border-b pb-3">
            <Button
              type="button"
              variant={mode === "login" ? "default" : "ghost"}
              size="sm"
              onClick={() => setMode("login")}
            >
              Sign In
            </Button>
            <Button
              type="button"
              variant={mode === "register" ? "default" : "ghost"}
              size="sm"
              onClick={() => setMode("register")}
            >
              New Student Registration
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === "register" && (
              <>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Full Name</label>
                  <Input
                    required
                    placeholder="e.g. Ananya Sharma"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1.5">
                    <label className="text-xs font-medium">Department</label>
                    <Input
                      required
                      value={department}
                      onChange={(e) => setDepartment(e.target.value)}
                    />
                  </div>
                  <div className="space-y-1.5">
                    <label className="text-xs font-medium">Semester</label>
                    <Input
                      type="number"
                      min={1}
                      max={8}
                      required
                      value={semester}
                      onChange={(e) => setSemester(Number(e.target.value))}
                    />
                  </div>
                </div>
              </>
            )}

            <div className="space-y-1.5">
              <label className="text-xs font-medium">Email</label>
              <Input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-medium">Password</label>
              <Input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>

            <Button type="submit" className="w-full" disabled={submitting}>
              {submitting && <Loader2 className="h-4 w-4 animate-spin" />}
              {mode === "login" ? "Sign In" : "Create Student Account"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
