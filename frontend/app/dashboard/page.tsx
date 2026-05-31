"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Briefcase,
  FileText,
  TrendingUp,
  RefreshCw,
  Search,
  Loader2,
  ArrowRight,
  Settings2,
  X,
  BarChart3,
  Building2,
  Globe,
  Bell,
  Star,
  CheckCircle2,
  Timer,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  getJobs,
  getProfile,
  searchJobs,
  matchAllJobs,
  getJobStats,
  isAuthenticated,
  type Job,
  type Profile,
} from "@/lib/api";
import { JobCard } from "@/components/job-card";

const SITES = ["linkedin", "indeed", "google", "glassdoor"];

export default function Dashboard() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);
  const [matching, setMatching] = useState(false);
  const [error, setError] = useState("");
  const [authed, setAuthed] = useState(false);

  const [searchTerm, setSearchTerm] = useState("software engineer");
  const [location, setLocation] = useState("");
  const [isRemote, setIsRemote] = useState(true);
  const [resultsWanted, setResultsWanted] = useState(50);
  const [hoursOld, setHoursOld] = useState(72);
  const [sites, setSites] = useState(SITES);
  const [showSearchConfig, setShowSearchConfig] = useState(false);

  useEffect(() => {
    setAuthed(isAuthenticated());
    loadData();
  }, []);

  async function loadData() {
    try {
      const [profileData, jobsData, statsData] = await Promise.all([
        getProfile().catch(() => null),
        getJobs({ limit: 10 }),
        getJobStats().catch(() => null),
      ]);
      setProfile(profileData);
      setJobs(jobsData);
      setStats(statsData);
    } catch (e) {
      setError("Could not connect to backend");
    } finally {
      setLoading(false);
    }
  }

  async function handleSearch() {
    setSearching(true);
    setError("");
    try {
      await searchJobs({ search_term: searchTerm, location, is_remote: isRemote, results_wanted: resultsWanted, hours_old: hoursOld, sites });
      const [jobsData, statsData] = await Promise.all([getJobs({ limit: 10 }), getJobStats().catch(() => null)]);
      setJobs(jobsData);
      setStats(statsData);
    } catch (e) {
      setError("Search failed");
    } finally {
      setSearching(false);
    }
  }

  async function handleMatchAll() {
    setMatching(true);
    try {
      await matchAllJobs();
      const [jobsData, statsData] = await Promise.all([getJobs({ limit: 10 }), getJobStats().catch(() => null)]);
      setJobs(jobsData);
      setStats(statsData);
    } catch (e) {
      setError("Matching failed.");
    } finally {
      setMatching(false);
    }
  }

  function toggleSite(site: string) {
    setSites((prev) => prev.includes(site) ? prev.filter((s) => s !== site) : [...prev, site]);
  }

  if (!authed) {
    return (
      <div className="max-w-3xl mx-auto text-center py-20 space-y-6">
        <Briefcase className="h-16 w-16 mx-auto text-primary opacity-60" />
        <h1 className="text-4xl font-bold">Welcome to JobForge</h1>
        <p className="text-lg text-muted-foreground max-w-lg mx-auto">
          The ultimate AI-powered job hunting platform. Upload your resume, discover matching jobs, tailor applications, and track your progress.
        </p>
        <div className="flex gap-4 justify-center">
          <Link href="/signup" className="px-6 py-3 rounded-lg bg-primary text-primary-foreground font-semibold hover:opacity-90">
            Get Started Free
          </Link>
          <Link href="/login" className="px-6 py-3 rounded-lg border border-border font-medium hover:bg-accent">
            Sign In
          </Link>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  const appCounts = stats?.application_counts || {};
  const totalApps = Object.values(appCounts).reduce((a: number, b: any) => a + (b || 0), 0);

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-muted-foreground mt-1">
            {profile ? `Welcome back, ${profile.full_name || "User"}` : "Upload your resume to get started"}
          </p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => setShowSearchConfig(!showSearchConfig)} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors">
            <Settings2 className="h-4 w-4" />
            Configure
          </button>
          <button onClick={handleMatchAll} disabled={matching} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors disabled:opacity-50">
            {matching ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
            {matching ? "Matching..." : "Match All"}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-lg bg-destructive/10 border border-destructive/30 text-destructive text-sm">{error}</div>
      )}

      {showSearchConfig && (
        <div className="p-6 rounded-xl border bg-card space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Search Configuration</h2>
            <button onClick={() => setShowSearchConfig(false)} className="p-1 rounded-md hover:bg-accent"><X className="h-4 w-4" /></button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Search Terms</label>
              <input type="text" value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
            <div>
              <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Location</label>
              <input type="text" value={location} onChange={(e) => setLocation(e.target.value)} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
            <div>
              <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Max Results</label>
              <input type="number" value={resultsWanted} onChange={(e) => setResultsWanted(Number(e.target.value))} min={5} max={200} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
            <div>
              <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Max Age (hours)</label>
              <input type="number" value={hoursOld} onChange={(e) => setHoursOld(Number(e.target.value))} min={1} max={720} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
          </div>
          <div>
            <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Job Sites</label>
            <div className="flex flex-wrap gap-2">
              {SITES.map((site) => (
                <button key={site} onClick={() => toggleSite(site)} className={cn("px-3 py-1.5 rounded-lg text-xs font-medium border transition-all", sites.includes(site) ? "bg-primary text-primary-foreground border-primary" : "border-border text-muted-foreground hover:border-primary/50")}>
                  {site.charAt(0).toUpperCase() + site.slice(1)}
                </button>
              ))}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" checked={isRemote} onChange={(e) => setIsRemote(e.target.checked)} className="rounded border-border" />
              <span className="text-sm">Remote only</span>
            </label>
          </div>
          <button onClick={handleSearch} disabled={searching || !searchTerm.trim()} className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50">
            {searching ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
            {searching ? "Searching..." : `Search ${resultsWanted} Jobs`}
          </button>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-blue-500/10"><Briefcase className="h-5 w-5 text-blue-500" /></div>
            <div>
              <p className="text-2xl font-bold">{stats?.total_jobs || 0}</p>
              <p className="text-xs text-muted-foreground">Total Jobs</p>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-green-500/10"><TrendingUp className="h-5 w-5 text-green-500" /></div>
            <div>
              <p className="text-2xl font-bold">{stats?.average_match_score || 0}%</p>
              <p className="text-xs text-muted-foreground">Avg Match</p>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-purple-500/10"><CheckCircle2 className="h-5 w-5 text-purple-500" /></div>
            <div>
              <p className="text-2xl font-bold">{appCounts.applied || 0}</p>
              <p className="text-xs text-muted-foreground">Applied</p>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-yellow-500/10"><Timer className="h-5 w-5 text-yellow-500" /></div>
            <div>
              <p className="text-2xl font-bold">{stats?.jobs_this_week || 0}</p>
              <p className="text-xs text-muted-foreground">This Week</p>
            </div>
          </div>
        </div>
      </div>

      {/* Pipeline Overview */}
      {totalApps > 0 && (
        <div className="p-6 rounded-xl border bg-card">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <BarChart3 className="h-4 w-4" />
            Application Pipeline
          </h2>
          <div className="grid grid-cols-5 gap-2">
            {[
              { key: "saved", label: "Saved", color: "bg-blue-500" },
              { key: "applied", label: "Applied", color: "bg-yellow-500" },
              { key: "interview", label: "Interview", color: "bg-purple-500" },
              { key: "offer", label: "Offer", color: "bg-green-500" },
              { key: "rejected", label: "Rejected", color: "bg-red-500" },
            ].map((s) => {
              const count = appCounts[s.key] || 0;
              const pct = totalApps > 0 ? (count / totalApps) * 100 : 0;
              return (
                <div key={s.key} className="text-center space-y-1">
                  <div className="text-lg font-bold">{count}</div>
                  <div className="w-full bg-muted rounded-full h-2">
                    <div className={cn(s.color, "h-2 rounded-full transition-all")} style={{ width: `${pct}%` }} />
                  </div>
                  <div className="text-[10px] text-muted-foreground">{s.label}</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Top Companies */}
      {stats?.top_companies?.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-5 rounded-xl border bg-card">
            <h3 className="text-sm font-semibold mb-3 flex items-center gap-2">
              <Building2 className="h-4 w-4" />
              Top Companies
            </h3>
            <div className="space-y-2">
              {stats.top_companies.slice(0, 5).map((c: any) => (
                <div key={c.name} className="flex items-center justify-between text-sm">
                  <span className="truncate">{c.name}</span>
                  <span className="text-muted-foreground ml-2">{c.count} jobs</span>
                </div>
              ))}
            </div>
          </div>
          <div className="p-5 rounded-xl border bg-card">
            <h3 className="text-sm font-semibold mb-3 flex items-center gap-2">
              <Globe className="h-4 w-4" />
              Job Sources
            </h3>
            <div className="space-y-2">
              {stats.top_sources.map((s: any) => (
                <div key={s.name} className="flex items-center justify-between text-sm">
                  <span className="capitalize">{s.name}</span>
                  <span className="text-muted-foreground ml-2">{s.count} jobs</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Recent Jobs */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">Recent Jobs</h2>
          <Link href="/jobs" className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-1">
            View all <ArrowRight className="h-3 w-3" />
          </Link>
        </div>
        <div className="space-y-3">
          {jobs.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <Briefcase className="h-12 w-12 mx-auto mb-3 opacity-50" />
              <p>No jobs yet. Click "Configure" to set up your search.</p>
            </div>
          ) : (
            jobs.map((job) => <JobCard key={job.id} job={job} />)
          )}
        </div>
      </div>

      {!profile && (
        <div className="p-6 rounded-xl border border-dashed border-primary/50 bg-primary/5 text-center">
          <FileText className="h-10 w-10 mx-auto mb-3 text-primary opacity-70" />
          <h3 className="text-lg font-semibold mb-1">Upload Your Resume</h3>
          <p className="text-sm text-muted-foreground mb-4">Get AI-powered match scores and tailored applications</p>
          <Link href="/resume" className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90">
            Upload Resume
          </Link>
        </div>
      )}
    </div>
  );
}
