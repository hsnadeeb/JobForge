"use client";

import { cn } from "@/lib/utils";

const statusStyles: Record<string, string> = {
  saved: "bg-blue-500/10 text-blue-500 border-blue-500/30",
  applied: "bg-yellow-500/10 text-yellow-500 border-yellow-500/30",
  interview: "bg-purple-500/10 text-purple-500 border-purple-500/30",
  offer: "bg-green-500/10 text-green-500 border-green-500/30",
  rejected: "bg-red-500/10 text-red-500 border-red-500/30",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border",
        statusStyles[status] || "bg-muted text-muted-foreground border-border"
      )}
    >
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}
