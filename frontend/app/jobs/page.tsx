"use client";

import { useEffect, useState } from "react";
import {
  Search,
  SlidersHorizontal,
  Loader2,
  Briefcase,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { getJobs, type Job } from "@/lib/api";
import { JobCard } from "@/components/job-card";

const STATUSES = ["", "new", "saved", "applied", "interview", "offer", "rejected"];
const SORT_OPTIONS = [
  { value: "match_score", label: "Match Score" },
  { value: "date", label: "Date" },
  { value: "title", label: "Title" },
  { value: "company", label: "Company" },
];

export default function JobsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [filterScore, setFilterScore] = useState(0);
  const [filterSource, setFilterSource] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [filterRemote, setFilterRemote] = useState<boolean | undefined>(undefined);
  const [sort, setSort] = useState("match_score");
  const [showFilters, setShowFilters] = useState(false);

  useEffect(() => { loadJobs(); }, []);

  async function loadJobs() {
    try {
      const data = await getJobs({ limit: 200 });
      setJobs(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  const sources = [...new Set(jobs.map((j) => j.source).filter(Boolean))];

  const filtered = jobs.filter((job) => {
    if (search && !job.title.toLowerCase().includes(search.toLowerCase()) && !job.company.toLowerCase().includes(search.toLowerCase()) && !job.location?.toLowerCase().includes(search.toLowerCase())) return false;
    if (filterScore > 0 && job.match_score < filterScore) return false;
    if (filterSource && job.source !== filterSource) return false;
    if (filterRemote !== undefined && job.is_remote !== filterRemote) return false;
    return true;
  });

  const sorted = [...filtered].sort((a, b) => {
    if (sort === "date") return new Date(b.date_posted || 0).getTime() - new Date(a.date_posted || 0).getTime();
    if (sort === "title") return a.title.localeCompare(b.title);
    if (sort === "company") return a.company.localeCompare(b.company);
    return b.match_score - a.match_score;
  });

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Jobs</h1>
          <p className="text-muted-foreground mt-1">{jobs.length} jobs discovered</p>
        </div>
        <div className="flex gap-2">
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30"
          >
            {SORT_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={cn(
              "inline-flex items-center gap-2 px-4 py-2 rounded-lg border text-sm font-medium transition-colors",
              showFilters || filterScore > 0 || filterSource || filterStatus || filterRemote !== undefined
                ? "bg-primary text-primary-foreground border-primary"
                : "border-border hover:bg-accent"
            )}
          >
            <SlidersHorizontal className="h-4 w-4" />
            Filters
          </button>
        </div>
      </div>

      <div className="flex gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search jobs by title, company, or location..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30"
          />
        </div>
      </div>

      {showFilters && (
        <div className="p-4 rounded-xl border bg-card space-y-4">
          <div className="flex items-center justify-between">
            <p className="text-sm font-medium">Filters</p>
            <button
              onClick={() => { setFilterScore(0); setFilterSource(""); setFilterStatus(""); setFilterRemote(undefined); }}
              className="text-xs text-muted-foreground hover:text-foreground"
            >
              Reset
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="text-xs text-muted-foreground uppercase tracking-wider">Min Score: {filterScore}%</label>
              <input type="range" min={0} max={100} value={filterScore} onChange={(e) => setFilterScore(Number(e.target.value))} className="w-full mt-2" />
            </div>
            <div>
              <label className="text-xs text-muted-foreground uppercase tracking-wider">Source</label>
              <select value={filterSource} onChange={(e) => setFilterSource(e.target.value)} className="w-full mt-1 px-3 py-2 rounded-lg border border-border bg-background text-sm">
                <option value="">All Sources</option>
                {sources.map((s) => <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-muted-foreground uppercase tracking-wider">Work Type</label>
              <select value={filterRemote === undefined ? "" : filterRemote ? "remote" : "onsite"} onChange={(e) => setFilterRemote(e.target.value === "" ? undefined : e.target.value === "remote" ? true : false)} className="w-full mt-1 px-3 py-2 rounded-lg border border-border bg-background text-sm">
                <option value="">All</option>
                <option value="remote">Remote</option>
                <option value="onsite">On-site</option>
              </select>
            </div>
            <div>
              <label className="text-xs text-muted-foreground uppercase tracking-wider">Status</label>
              <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)} className="w-full mt-1 px-3 py-2 rounded-lg border border-border bg-background text-sm">
                <option value="">All</option>
                <option value="new">New (Not Applied)</option>
                <option value="saved">Saved</option>
                <option value="applied">Applied</option>
                <option value="interview">Interview</option>
                <option value="offer">Offer</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>
          </div>
        </div>
      )}

      {loading ? (
        <div className="flex items-center justify-center h-64"><Loader2 className="h-8 w-8 animate-spin text-muted-foreground" /></div>
      ) : sorted.length === 0 ? (
        <div className="text-center py-16 text-muted-foreground">
          <Search className="h-12 w-12 mx-auto mb-3 opacity-50" />
          <p className="text-lg font-medium">No jobs found</p>
          <p className="text-sm mt-1">Try searching from the dashboard or adjust your filters</p>
        </div>
      ) : (
        <div className="space-y-3">
          <p className="text-xs text-muted-foreground">Showing {sorted.length} of {jobs.length} jobs</p>
          {sorted.map((job) => <JobCard key={job.id} job={job} />)}
        </div>
      )}
    </div>
  );
}
