"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Loader2, GitCompare, ArrowLeft, ExternalLink, MapPin, DollarSign, Briefcase } from "lucide-react";
import { cn } from "@/lib/utils";
import { getJobs, compareJobs, type Job } from "@/lib/api";

export default function ComparePage() {
  const router = useRouter();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selected, setSelected] = useState<number[]>([]);
  const [comparison, setComparison] = useState<Record<string, any>[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [comparing, setComparing] = useState(false);

  useEffect(() => {
    getJobs({ limit: 100 }).then(setJobs).catch(() => {}).finally(() => setLoading(false));
  }, []);

  function toggleJob(id: number) {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  }

  async function handleCompare() {
    if (selected.length < 2) return;
    setComparing(true);
    try {
      const result = await compareJobs(selected);
      setComparison(result.jobs);
    } catch (e) {
      console.error(e);
    } finally {
      setComparing(false);
    }
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64"><Loader2 className="h-8 w-8 animate-spin text-muted-foreground" /></div>;
  }

  if (comparison) {
    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <button onClick={() => setComparison(null)} className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
          <ArrowLeft className="h-4 w-4" /> Back to selection
        </button>
        <h1 className="text-3xl font-bold">Job Comparison</h1>
        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            <thead>
              <tr className="border-b border-border">
                <th className="text-left p-3 text-sm font-medium text-muted-foreground w-48">Feature</th>
                {comparison.map((j) => (
                  <th key={j.id} className="p-3 text-left">
                    <p className="font-semibold">{j.title}</p>
                    <p className="text-xs text-muted-foreground">{j.company}</p>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {[
                { label: "Company", key: "company" },
                { label: "Location", key: "location" },
                { label: "Salary", key: "salary" },
                { label: "Type", key: "job_type" },
                { label: "Remote", key: "is_remote", render: (v: unknown) => v ? "✓" : "✗" },
                { label: "Source", key: "source" },
                { label: "Match Score", key: "match_score", render: (v: unknown) => <span className={cn("font-bold", Number(v) >= 80 ? "text-green-500" : Number(v) >= 60 ? "text-yellow-500" : "text-red-500")}>{Math.round(Number(v))}%</span> },
                { label: "Match Reasoning", key: "match_reasoning" },
              ].map((row: { label: string; key: string; render?: (v: unknown) => React.ReactNode }) => (
                <tr key={row.label} className="border-b border-border/50">
                  <td className="p-3 text-sm font-medium text-muted-foreground">{row.label}</td>
                  {comparison.map((j) => (
                    <td key={j.id} className="p-3 text-sm">
                      {row.render ? row.render(j[row.key]) : String(j[row.key] || "-")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <a href="/jobs" className="inline-flex items-center gap-1 text-sm text-primary hover:underline">
          <ArrowLeft className="h-4 w-4" /> Back to Jobs
        </a>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold flex items-center gap-2">
          <GitCompare className="h-6 w-6" /> Compare Jobs
        </h1>
        <p className="text-muted-foreground mt-1">Select 2-4 jobs to compare side by side</p>
      </div>

      {selected.length > 0 && (
        <div className="flex items-center justify-between p-4 rounded-xl bg-primary/5 border border-primary/20">
          <span className="text-sm">{selected.length} job{selected.length > 1 ? "s" : ""} selected</span>
          <button
            onClick={handleCompare}
            disabled={selected.length < 2 || comparing}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-50"
          >
            {comparing ? <Loader2 className="h-4 w-4 animate-spin" /> : <GitCompare className="h-4 w-4" />}
            {comparing ? "Comparing..." : `Compare (${selected.length})`}
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {jobs.map((job) => {
          const isSelected = selected.includes(job.id);
          return (
            <div
              key={job.id}
              onClick={() => toggleJob(job.id)}
              className={cn(
                "p-4 rounded-xl border cursor-pointer transition-all",
                isSelected
                  ? "border-primary bg-primary/5 ring-1 ring-primary"
                  : "bg-card hover:border-primary/30"
              )}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold truncate">{job.title}</p>
                  <p className="text-xs text-muted-foreground">{job.company}</p>
                  <div className="flex flex-wrap gap-x-3 gap-y-1 mt-1 text-[10px] text-muted-foreground">
                    {job.location && <span>{job.location}</span>}
                    {job.salary && <span>{job.salary}</span>}
                    {job.job_type && <span>{job.job_type}</span>}
                  </div>
                </div>
                <div
                  className={cn(
                    "w-5 h-5 rounded border-2 flex items-center justify-center flex-shrink-0 mt-0.5",
                    isSelected ? "border-primary bg-primary" : "border-border"
                  )}
                >
                  {isSelected && <div className="w-2 h-2 rounded-sm bg-primary-foreground" />}
                </div>
              </div>
              <div className="flex items-center gap-2 mt-2">
                <span className={cn("text-xs font-bold", job.match_score >= 80 ? "text-green-500" : job.match_score >= 60 ? "text-yellow-500" : "text-muted-foreground")}>
                  {Math.round(job.match_score)}% match
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
