"use client";

import { cn } from "@/lib/utils";

interface MatchScoreProps {
  score: number;
  reasoning?: string;
  size?: "sm" | "lg";
}

export function MatchScore({ score, reasoning, size = "sm" }: MatchScoreProps) {
  const color =
    score >= 80
      ? "text-green-500"
      : score >= 60
      ? "text-yellow-500"
      : score >= 40
      ? "text-orange-500"
      : "text-red-500";

  const ringColor =
    score >= 80
      ? "stroke-green-500"
      : score >= 60
      ? "stroke-yellow-500"
      : score >= 40
      ? "stroke-orange-500"
      : "stroke-red-500";

  const sizeClasses = size === "lg" ? "h-20 w-20" : "h-12 w-12";
  const textSize = size === "lg" ? "text-2xl" : "text-sm";
  const strokeWidth = size === "lg" ? 6 : 4;

  const circumference = 2 * Math.PI * 38;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className={cn("flex flex-col items-center gap-1")}>
      <div className={cn("relative", sizeClasses)}>
        <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
          <circle
            cx="50"
            cy="50"
            r="38"
            fill="none"
            stroke="hsl(var(--muted))"
            strokeWidth={strokeWidth}
          />
          <circle
            cx="50"
            cy="50"
            r="38"
            fill="none"
            className={ringColor}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: "stroke-dashoffset 0.5s ease" }}
          />
        </svg>
        <div
          className={cn(
            "absolute inset-0 flex items-center justify-center font-bold",
            color,
            textSize
          )}
        >
          {Math.round(score)}
        </div>
      </div>
      {reasoning && size === "lg" && (
        <p className="text-xs text-muted-foreground text-center max-w-[200px]">
          {reasoning}
        </p>
      )}
    </div>
  );
}
