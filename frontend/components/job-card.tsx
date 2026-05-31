"use client";

import Link from "next/link";
import {
  Building2,
  MapPin,
  Briefcase,
  ExternalLink,
} from "lucide-react";
import { cn, formatDate, matchColor } from "@/lib/utils";
import type { Job } from "@/lib/api";

export function JobCard({ job }: { job: Job }) {
  return (
    <Link
      href={`/jobs/${job.id}`}
      className={cn(
        "block p-5 rounded-xl border transition-all hover:shadow-md hover:border-primary/50",
        "bg-card text-card-foreground"
      )}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              {job.source}
            </span>
            {job.is_remote && (
              <span className="text-xs bg-primary/10 text-primary px-2 py-0.5 rounded-full">
                Remote
              </span>
            )}
          </div>
          <h3 className="text-lg font-semibold truncate">{job.title}</h3>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-2 text-sm text-muted-foreground">
            <span className="flex items-center gap-1">
              <Building2 className="h-3.5 w-3.5" />
              {job.company}
            </span>
            <span className="flex items-center gap-1">
              <MapPin className="h-3.5 w-3.5" />
              {job.location || "Remote"}
            </span>
            {job.job_type && (
              <span className="flex items-center gap-1">
                <Briefcase className="h-3.5 w-3.5" />
                {job.job_type}
              </span>
            )}
          </div>
          <p className="mt-2 text-sm text-muted-foreground line-clamp-2">
            {job.description}
          </p>
          <div className="flex items-center gap-2 mt-3 text-xs text-muted-foreground">
            {job.date_posted && (
              <span>{formatDate(job.date_posted)}</span>
            )}
            {job.salary && (
              <>
                <span>·</span>
                <span>{job.salary}</span>
              </>
            )}
          </div>
        </div>
        <div className="flex flex-col items-center gap-1">
          <div
            className={cn(
              "text-2xl font-bold",
              matchColor(job.match_score)
            )}
          >
            {Math.round(job.match_score)}
          </div>
          <span className="text-[10px] text-muted-foreground uppercase tracking-wider">
            Match
          </span>
          <ExternalLink className="h-3.5 w-3.5 text-muted-foreground mt-1" />
        </div>
      </div>
    </Link>
  );
}
