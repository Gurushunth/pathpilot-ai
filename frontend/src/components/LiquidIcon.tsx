"use client";

import React from "react";
import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface LiquidIconProps {
  icon: LucideIcon;
  size?: "sm" | "md" | "lg";
  variant?: "caramel" | "latte" | "espresso";
  delaySeconds?: number;
  className?: string;
}

const SIZE_CLASSES = {
  sm: "h-9 w-9",
  md: "h-12 w-12",
  lg: "h-14 w-14",
};

const ICON_SIZES = {
  sm: "h-4 w-4",
  md: "h-5 w-5",
  lg: "h-6 w-6",
};

const VARIANT_CLASSES = {
  caramel:
    "bg-gradient-to-br from-[#e2b07e] via-[#b86732] to-[#7d3f1a] text-[#fffaf3] shadow-[0_8px_20px_-6px_rgba(143,75,34,0.48)]",
  latte:
    "bg-gradient-to-br from-[#f6e8d5] via-[#e4c6a4] to-[#c79565] text-[#4a2b16] shadow-[0_8px_18px_-6px_rgba(168,118,72,0.35)]",
  espresso:
    "bg-gradient-to-br from-[#9e5b31] via-[#6e3819] to-[#42200d] text-[#fdf4e7] shadow-[0_8px_20px_-6px_rgba(66,32,13,0.5)]",
};

/**
 * Renders a Lucide icon inside a continuously morphing liquid-droplet container
 * with a subtle specular highlight and hover bounce.
 */
export function LiquidIcon({
  icon: Icon,
  size = "md",
  variant = "caramel",
  delaySeconds = 0,
  className,
}: LiquidIconProps) {
  return (
    <div
      style={{ animationDelay: `${delaySeconds}s` }}
      className={cn(
        "relative inline-flex shrink-0 items-center justify-center animate-liquid-morph transition-transform duration-300 group-hover:scale-110 group-hover:rotate-3",
        SIZE_CLASSES[size],
        VARIANT_CLASSES[variant],
        className
      )}
    >
      {/* Specular liquid highlight */}
      <span
        aria-hidden="true"
        className="pointer-events-none absolute left-1.5 top-1.5 h-2.5 w-3.5 rounded-full bg-white/35 blur-[1px] -rotate-25"
      />
      <Icon className={cn("relative z-10 drop-shadow-xs", ICON_SIZES[size])} />
    </div>
  );
}
