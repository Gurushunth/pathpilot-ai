"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Bot,
  Briefcase,
  Compass,
  FileSearch,
  GraduationCap,
  LayoutDashboard,
  LineChart,
  LogIn,
  LogOut,
  Map,
  Menu,
  MessageSquareCode,
  Moon,
  Sun,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import { useTheme } from "@/components/ThemeProvider";
import { ParticleBackground } from "@/components/ParticleBackground";
import { LiquidIcon } from "@/components/LiquidIcon";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const NAV_ITEMS = [
  { href: "/", label: "Platform Overview", icon: Compass },
  { href: "/admission", label: "1. Admission Assistant", icon: Bot },
  { href: "/dashboard", label: "Student Dashboard", icon: LayoutDashboard },
  { href: "/management", label: "2. Management", icon: Users, adminBadge: true },
  { href: "/performance", label: "3. Performance Predictor", icon: LineChart },
  { href: "/resume", label: "4. AI Resume Analyzer", icon: FileSearch },
  { href: "/careers", label: "5. Career Engine", icon: Briefcase },
  { href: "/learning", label: "6. Learning Path", icon: Map },
  { href: "/interview", label: "7. AI Mock Interview", icon: MessageSquareCode },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [mobileOpen, setMobileOpen] = useState(false);

  const SidebarContent = () => (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-3 border-b border-border/70 px-5 py-4">
        <LiquidIcon icon={GraduationCap} size="sm" variant="caramel" />
        <div>
          <span className="font-display text-base font-bold tracking-tight">PathPilot AI</span>
          <p className="text-[11px] text-muted-foreground">Admission → Career</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setMobileOpen(false)}
              className={cn(
                "flex items-center justify-between rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200",
                active
                  ? "bg-primary text-primary-foreground shadow-sm"
                  : "text-muted-foreground hover:translate-x-1 hover:bg-accent/80 hover:text-foreground"
              )}
            >
              <span className="flex items-center gap-2.5 truncate">
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </span>
              {item.adminBadge && (
                <span
                  className={cn(
                    "ml-2 rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase",
                    active
                      ? "bg-primary-foreground/20 text-primary-foreground"
                      : "bg-secondary text-secondary-foreground"
                  )}
                >
                  Admin
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      <div className="border-t p-4 space-y-3">
        {user ? (
          <div className="rounded-lg bg-secondary/70 p-3">
            <div className="flex items-center justify-between gap-2">
              <p className="text-xs font-semibold truncate">{user.full_name}</p>
              <Badge variant={user.role === "admin" ? "warning" : "default"}>
                {user.role}
              </Badge>
            </div>
            <p className="text-[11px] text-muted-foreground truncate mt-0.5">{user.email}</p>
            <Button
              variant="outline"
              size="sm"
              className="mt-2.5 w-full"
              onClick={() => {
                logout();
                router.push("/login");
              }}
            >
              <LogOut className="h-3.5 w-3.5" />
              Sign out
            </Button>
          </div>
        ) : (
          <Link href="/login" onClick={() => setMobileOpen(false)}>
            <Button className="w-full" size="sm">
              <LogIn className="h-4 w-4" />
              Sign in (Demo Ready)
            </Button>
          </Link>
        )}
      </div>
    </div>
  );

  return (
    <div className="relative min-h-screen flex bg-background text-foreground">
      <ParticleBackground />
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-[272px] lg:flex-col lg:fixed lg:inset-y-0 z-20 border-r border-border/70 liquid-glass">
        <SidebarContent />
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-black/50 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-[272px] max-w-[82vw] bg-card border-r h-full">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute right-3 top-4 rounded-md p-1 text-muted-foreground hover:text-foreground"
              aria-label="Close sidebar"
            >
              <X className="h-5 w-5" />
            </button>
            <SidebarContent />
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="relative z-10 flex-1 flex flex-col lg:pl-[272px] min-w-0">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-border/70 liquid-glass px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </Button>
            <div className="hidden sm:flex items-center gap-2 text-xs text-muted-foreground">
              <span className="font-semibold text-foreground">SVC Buildathon 2026</span>
              <span>•</span>
              <span>Unified Education & Career Intelligence</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {user && (
              <Link href={user.role === "admin" ? "/management" : "/dashboard"}>
                <Badge variant="outline" className="cursor-pointer hover:bg-accent">
                  {user.role === "admin" ? "Admin Console" : "My Student Profile"}
                </Badge>
              </Link>
            )}
            <Button
              variant="outline"
              size="icon"
              onClick={toggleTheme}
              aria-label="Toggle dark or light mode"
              title="Toggle theme"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
