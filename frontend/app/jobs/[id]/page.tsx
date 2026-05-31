"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Building2,
  MapPin,
  Briefcase,
  ExternalLink,
  Calendar,
  DollarSign,
  Sparkles,
  FileText,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Send,
  X,
  GraduationCap,
  Target,
  BookOpen,
  TrendingUp,
  HelpCircle,
  Bookmark,
  Archive,
} from "lucide-react";
import { cn, formatDate } from "@/lib/utils";
import {
  getJob,
  tailorResume,
  generateCoverLetter,
  updateApplicationStatus,
  matchSingleJob,
  autoApply,
  quickApply,
  generateInterviewQuestions,
  getInterviewQuestions,
  generateSkillGapAnalysis,
  getSkillGapAnalysis,
  getSalaryInsight,
  getCompanyResearch,
  checkAtsScore,
  updateApplicationDetails,
  getApplications,
  type Job,
  type InterviewQuestion,
  type SkillGapAnalysis,
  type SalaryInsight,
  type CompanyInfo,
  type Application,
} from "@/lib/api";
import { MatchScore } from "@/components/match-score";
import { StatusBadge } from "@/components/status-badge";

export default function JobDetailPage() {
  const params = useParams();
  const id = Number(params.id);

  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("saved");
  const [appNotes, setAppNotes] = useState("");
  const [tailoring, setTailoring] = useState(false);
  const [letterLoading, setLetterLoading] = useState(false);
  const [tailoredText, setTailoredText] = useState("");
  const [coverLetter, setCoverLetter] = useState("");
  const [matching, setMatching] = useState(false);

  const [autoApplying, setAutoApplying] = useState(false);
  const [showAutoApplyModal, setShowAutoApplyModal] = useState(false);
  const [applyResult, setApplyResult] = useState<{ success: boolean; message: string; screenshot: string | null } | null>(null);

  const [questions, setQuestions] = useState<InterviewQuestion[]>([]);
  const [questionsLoading, setQuestionsLoading] = useState(false);
  const [showQuestions, setShowQuestions] = useState(false);

  const [skillGap, setSkillGap] = useState<SkillGapAnalysis | null>(null);
  const [skillGapLoading, setSkillGapLoading] = useState(false);
  const [showSkillGap, setShowSkillGap] = useState(false);

  const [salaryInsight, setSalaryInsight] = useState<SalaryInsight | null>(null);
  const [salaryLoading, setSalaryLoading] = useState(false);
  const [showSalary, setShowSalary] = useState(false);

  const [companyInfo, setCompanyInfo] = useState<CompanyInfo | null>(null);
  const [companyLoading, setCompanyLoading] = useState(false);
  const [showCompany, setShowCompany] = useState(false);

  const [atsResult, setAtsResult] = useState<any>(null);
  const [atsLoading, setAtsLoading] = useState(false);
  const [showAts, setShowAts] = useState(false);

  useEffect(() => {
    if (id) loadJob();
  }, [id]);

  async function loadJob() {
    try {
      const data = await getJob(id);
      setJob(data);
      const apps = await getApplications();
      const app = apps.find((a) => a.job_id === id);
      if (app) {
        setStatus(app.status);
        setAppNotes(app.notes || "");
      }
    } catch (e) {
      setError("Job not found");
    } finally {
      setLoading(false);
    }
  }

  async function handleMatch() {
    if (!job) return;
    setMatching(true);
    try {
      const result = await matchSingleJob(job.id);
      setJob({ ...job, match_score: result.score, match_reasoning: result.reasoning });
    } catch (e) {
      setError("Matching failed.");
    } finally {
      setMatching(false);
    }
  }

  async function handleTailor() {
    if (!job) return;
    setTailoring(true);
    setError("");
    try {
      const result = await tailorResume(job.id);
      setTailoredText(result.text);
      setStatus("applied");
    } catch (e: any) {
      setError(e.message || "Failed to tailor resume.");
    } finally {
      setTailoring(false);
    }
  }

  async function handleCoverLetter() {
    if (!job) return;
    setLetterLoading(true);
    setError("");
    try {
      const result = await generateCoverLetter(job.id);
      setCoverLetter(result.cover_letter);
    } catch (e: any) {
      setError(e.message || "Failed to generate cover letter.");
    } finally {
      setLetterLoading(false);
    }
  }

  async function handleStatusChange(newStatus: string) {
    if (!job) return;
    try {
      await updateApplicationStatus(job.id, newStatus);
      setStatus(newStatus);
    } catch (e) {
      setError("Status update failed.");
    }
  }

  async function handleInterviewQuestions() {
    if (!job) return;
    setQuestionsLoading(true);
    setShowQuestions(true);
    try {
      const existing = await getInterviewQuestions(job.id);
      if (existing.length > 0) {
        setQuestions(existing);
      } else {
        const qs = await generateInterviewQuestions(job.id);
        setQuestions(qs);
      }
    } catch (e: any) {
      setError(e.message || "Failed to generate questions");
    } finally {
      setQuestionsLoading(false);
    }
  }

  async function handleSkillGap() {
    if (!job) return;
    setSkillGapLoading(true);
    setShowSkillGap(true);
    try {
      const existing = await getSkillGapAnalysis(job.id);
      if (existing.gaps.length > 0) {
        setSkillGap(existing);
      } else {
        const result = await generateSkillGapAnalysis(job.id);
        setSkillGap(result);
      }
    } catch (e: any) {
      setError(e.message || "Failed to analyze skill gaps");
    } finally {
      setSkillGapLoading(false);
    }
  }

  async function handleSalaryInsight() {
    if (!job) return;
    setSalaryLoading(true);
    setShowSalary(true);
    try {
      const result = await getSalaryInsight(job.id);
      setSalaryInsight(result);
    } catch (e: any) {
      setError(e.message || "Failed to get salary insight");
    } finally {
      setSalaryLoading(false);
    }
  }

  async function handleCompanyResearch() {
    if (!job) return;
    setCompanyLoading(true);
    setShowCompany(true);
    try {
      const result = await getCompanyResearch(job.company);
      setCompanyInfo(result);
    } catch (e: any) {
      setError(e.message || "Failed to research company");
    } finally {
      setCompanyLoading(false);
    }
  }

  async function handleAtsCheck() {
    if (!job) return;
    setAtsLoading(true);
    setShowAts(true);
    try {
      const result = await checkAtsScore(job.id);
      setAtsResult(result);
    } catch (e: any) {
      setError(e.message || "Failed to check ATS score");
    } finally {
      setAtsLoading(false);
    }
  }

  async function handleAutoApply() {
    if (!job) return;
    setAutoApplying(true);
    setShowAutoApplyModal(true);
    setApplyResult(null);
    try {
      const result = await autoApply(job.id);
      setApplyResult(result);
      if (result.success) setStatus("applied");
    } catch (e: any) {
      setApplyResult({ success: false, message: e.message || "Auto-apply failed", screenshot: null });
    } finally {
      setAutoApplying(false);
    }
  }

  async function handleQuickApply() {
    if (!job) return;
    try { await quickApply(job.id); } catch (e) { /* ignore */ }
    if (job.url) window.open(job.url, "_blank", "noopener,noreferrer");
    handleStatusChange("applied");
  }

  async function saveNotes() {
    if (!job) return;
    try {
      await updateApplicationDetails(job.id, { notes: appNotes });
    } catch (e) { /* ignore */ }
  }

  if (loading) {
    return <div className="flex items-center justify-center h-64"><Loader2 className="h-8 w-8 animate-spin text-muted-foreground" /></div>;
  }
  if (!job) {
    return (
      <div className="text-center py-16 text-muted-foreground">
        <AlertCircle className="h-12 w-12 mx-auto mb-3 opacity-50" />
        <p className="text-lg font-medium">Job not found</p>
        <Link href="/jobs" className="text-primary hover:underline mt-2 inline-block">Back to jobs</Link>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <Link href="/jobs" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
        <ArrowLeft className="h-4 w-4" /> Back to jobs
      </Link>

      {error && (
        <div className="flex items-center gap-2 p-4 rounded-lg bg-destructive/10 border border-destructive/30 text-destructive text-sm">
          <AlertCircle className="h-4 w-4 flex-shrink-0" /> {error}
        </div>
      )}

      <div className="rounded-xl border bg-card p-6 space-y-4">
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2 flex-wrap">
              <span className="text-xs font-medium uppercase tracking-wider text-muted-foreground">{job.source}</span>
              {job.is_remote && <span className="text-xs bg-primary/10 text-primary px-2 py-0.5 rounded-full">Remote</span>}
              <StatusBadge status={status} />
            </div>
            <h1 className="text-2xl font-bold">{job.title}</h1>
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-2 text-sm text-muted-foreground">
              <span className="flex items-center gap-1"><Building2 className="h-3.5 w-3.5" /> {job.company}</span>
              <span className="flex items-center gap-1"><MapPin className="h-3.5 w-3.5" /> {job.location || "Remote"}</span>
              {job.job_type && <span className="flex items-center gap-1"><Briefcase className="h-3.5 w-3.5" /> {job.job_type}</span>}
              {job.salary && <span className="flex items-center gap-1"><DollarSign className="h-3.5 w-3.5" /> {job.salary}</span>}
              {job.date_posted && <span className="flex items-center gap-1"><Calendar className="h-3.5 w-3.5" /> {formatDate(job.date_posted)}</span>}
            </div>
          </div>
          <MatchScore score={job.match_score} reasoning={job.match_reasoning} size="lg" />
        </div>
        {job.url && (
          <a href={job.url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-sm text-primary hover:underline">
            <ExternalLink className="h-3.5 w-3.5" /> View original listing
          </a>
        )}
      </div>

      {/* AI Actions */}
      <div className="flex flex-wrap gap-2">
        <button onClick={handleMatch} disabled={matching} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors disabled:opacity-50">
          {matching ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {matching ? "Matching..." : "Re-match"}
        </button>
        <button onClick={handleTailor} disabled={tailoring} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-50">
          {tailoring ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
          {tailoring ? "Tailoring..." : "Tailor Resume"}
        </button>
        <button onClick={handleCoverLetter} disabled={letterLoading} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-secondary text-secondary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-50">
          {letterLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileText className="h-4 w-4" />}
          {letterLoading ? "Generating..." : "Cover Letter"}
        </button>
        <button onClick={handleInterviewQuestions} disabled={questionsLoading} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent disabled:opacity-50">
          {questionsLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <HelpCircle className="h-4 w-4" />}
          {questionsLoading ? "Loading..." : "Interview Q&A"}
        </button>
        <button onClick={handleSkillGap} disabled={skillGapLoading} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent disabled:opacity-50">
          {skillGapLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Target className="h-4 w-4" />}
          {skillGapLoading ? "Analyzing..." : "Skill Gaps"}
        </button>
        <button onClick={handleSalaryInsight} disabled={salaryLoading} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent disabled:opacity-50">
          {salaryLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <TrendingUp className="h-4 w-4" />}
          {salaryLoading ? "Loading..." : "Salary Insight"}
        </button>
        <button onClick={handleCompanyResearch} disabled={companyLoading} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent disabled:opacity-50">
          {companyLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Building2 className="h-4 w-4" />}
          {companyLoading ? "Researching..." : "Company"}
        </button>
        <button onClick={handleAtsCheck} disabled={atsLoading} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent disabled:opacity-50">
          {atsLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <GraduationCap className="h-4 w-4" />}
          {atsLoading ? "Checking..." : "ATS Score"}
        </button>
      </div>

      {/* Auto Apply */}
      <div className="flex flex-wrap gap-2 border-t border-border pt-4">
        <button onClick={handleAutoApply} disabled={autoApplying} className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-green-600 text-white text-sm font-semibold hover:bg-green-700 transition-colors disabled:opacity-50 shadow-sm">
          {autoApplying ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          {autoApplying ? "Applying..." : "Auto Apply (LinkedIn)"}
        </button>
        <button onClick={handleQuickApply} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors">
          <ExternalLink className="h-4 w-4" /> Quick Apply
        </button>
      </div>

      {/* Status */}
      <div className="flex flex-wrap gap-2">
        {["saved", "applied", "interview", "offer", "rejected"].map((s) => (
          <button key={s} onClick={() => handleStatusChange(s)} className={cn("px-3 py-1.5 rounded-lg text-xs font-medium border transition-all", status === s ? "bg-primary text-primary-foreground border-primary" : "border-border text-muted-foreground hover:border-primary/50")}>
            {s.charAt(0).toUpperCase() + s.slice(1)}
          </button>
        ))}
      </div>

      {/* Notes */}
      <div className="tool-section">
        <label className="text-xs font-medium text-muted-foreground">Notes</label>
        <textarea value={appNotes} onChange={(e) => setAppNotes(e.target.value)} rows={3} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 resize-none" placeholder="Add notes about this application..." />
        <button onClick={saveNotes} className="px-3 py-1.5 rounded-lg bg-primary text-primary-foreground text-xs font-medium hover:opacity-90">Save Notes</button>
      </div>

      {/* Job Description */}
      <div className="rounded-xl border bg-card p-6">
        <h2 className="text-lg font-semibold mb-3">Job Description</h2>
        <div className="text-sm text-muted-foreground whitespace-pre-wrap leading-relaxed">{job.description || "No description available."}</div>
      </div>

      {/* Tailored Resume */}
      {tailoredText && (
        <div className="rounded-xl border bg-card p-6">
          <h2 className="text-lg font-semibold mb-3 flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-500" /> Tailored Resume</h2>
          <div className="text-sm text-muted-foreground whitespace-pre-wrap leading-relaxed">{tailoredText}</div>
        </div>
      )}

      {/* Cover Letter */}
      {coverLetter && (
        <div className="rounded-xl border bg-card p-6">
          <h2 className="text-lg font-semibold mb-3 flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-green-500" /> Cover Letter</h2>
          <div className="text-sm text-muted-foreground whitespace-pre-wrap leading-relaxed">{coverLetter}</div>
        </div>
      )}

      {/* Interview Questions */}
      {showQuestions && (
        <div className="tool-section">
          <h3 className="font-semibold flex items-center gap-2"><HelpCircle className="h-4 w-4" /> Interview Questions</h3>
          {questionsLoading ? (
            <div className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="h-4 w-4 animate-spin" /> Generating questions...</div>
          ) : questions.length === 0 ? (
            <p className="text-sm text-muted-foreground">No questions generated yet.</p>
          ) : (
            <div className="space-y-3">
              {questions.map((q) => (
                <details key={q.id} className="border rounded-lg p-3">
                  <summary className="text-sm font-medium cursor-pointer">
                    <span className={cn("inline-block px-1.5 py-0.5 rounded text-[10px] font-bold mr-2", q.difficulty === "hard" ? "bg-red-500/10 text-red-500" : q.difficulty === "medium" ? "bg-yellow-500/10 text-yellow-500" : "bg-green-500/10 text-green-500")}>{q.difficulty}</span>
                    <span className={cn("inline-block px-1.5 py-0.5 rounded text-[10px] font-bold mr-2 bg-muted")}>{q.category}</span>
                    {q.question}
                  </summary>
                  <p className="text-sm text-muted-foreground mt-2 pl-2 border-l-2 border-primary/30">{q.answer}</p>
                </details>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Skill Gap */}
      {showSkillGap && skillGap && (
        <div className="tool-section">
          <h3 className="font-semibold flex items-center gap-2"><Target className="h-4 w-4" /> Skill Gap Analysis</h3>
          {skillGapLoading ? (
            <div className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="h-4 w-4 animate-spin" /> Analyzing...</div>
          ) : (
            <div className="space-y-2">
              {skillGap.gaps.map((g, i) => (
                <div key={i} className="flex items-center justify-between text-sm p-2 rounded-lg bg-muted/30">
                  <div className="flex items-center gap-2">
                    <span className={g.has_skill ? "text-green-500" : "text-red-500"}>{g.has_skill ? "✓" : "✗"}</span>
                    <span>{g.skill}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={cn("text-[10px] px-1.5 py-0.5 rounded font-medium", g.importance === "critical" ? "bg-red-500/10 text-red-500" : g.importance === "important" ? "bg-yellow-500/10 text-yellow-500" : "bg-blue-500/10 text-blue-500")}>{g.importance}</span>
                    <span className="text-[10px] text-muted-foreground">{g.category}</span>
                  </div>
                </div>
              ))}
              {skillGap.recommended_courses.length > 0 && (
                <div className="mt-3">
                  <p className="text-xs font-medium text-muted-foreground mb-1">Learning Recommendations:</p>
                  {skillGap.recommended_courses.map((r, i) => (
                    <p key={i} className="text-xs text-muted-foreground pl-2">• {r}</p>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Salary Insight */}
      {showSalary && salaryInsight && (
        <div className="tool-section">
          <h3 className="font-semibold flex items-center gap-2"><TrendingUp className="h-4 w-4" /> Salary Insights</h3>
          {salaryLoading ? <div className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="h-4 w-4 animate-spin" /> Loading...</div> : (
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <p className="text-2xl font-bold text-green-500">${(salaryInsight.market_min / 1000).toFixed(0)}k</p>
                <p className="text-xs text-muted-foreground">Market Min</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold">${(salaryInsight.market_median / 1000).toFixed(0)}k</p>
                <p className="text-xs text-muted-foreground">Market Median</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-blue-500">${(salaryInsight.market_max / 1000).toFixed(0)}k</p>
                <p className="text-xs text-muted-foreground">Market Max</p>
              </div>
            </div>
          )}
          {salaryInsight.negotiation_tips && (
            <div className="p-3 rounded-lg bg-primary/5 border border-primary/20 text-sm">
              <p className="font-medium text-xs mb-1">💡 Negotiation Tip</p>
              <p className="text-muted-foreground text-xs">{salaryInsight.negotiation_tips}</p>
            </div>
          )}
        </div>
      )}

      {/* Company Info */}
      {showCompany && companyInfo && (
        <div className="tool-section">
          <h3 className="font-semibold flex items-center gap-2"><Building2 className="h-4 w-4" /> {companyInfo.name}</h3>
          {companyLoading ? <div className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="h-4 w-4 animate-spin" /> Researching...</div> : (
            <div className="space-y-3 text-sm">
              {companyInfo.industry && <p><span className="text-muted-foreground">Industry:</span> {companyInfo.industry}</p>}
              {companyInfo.size && <p><span className="text-muted-foreground">Size:</span> {companyInfo.size}</p>}
              {companyInfo.headquarters && <p><span className="text-muted-foreground">HQ:</span> {companyInfo.headquarters}</p>}
              {companyInfo.description && <p className="text-muted-foreground">{companyInfo.description}</p>}
              {companyInfo.culture && (
                <div className="p-3 rounded-lg bg-muted/30">
                  <p className="font-medium text-xs mb-1">Culture</p>
                  <p className="text-muted-foreground text-xs">{companyInfo.culture}</p>
                </div>
              )}
              {companyInfo.rating > 0 && <p className="text-yellow-500">★ {companyInfo.rating.toFixed(1)} / 5.0</p>}
              {companyInfo.careers_url && <a href={companyInfo.careers_url} target="_blank" className="text-primary hover:underline text-xs flex items-center gap-1"><ExternalLink className="h-3 w-3" /> Careers Page</a>}
            </div>
          )}
        </div>
      )}

      {/* ATS Score */}
      {showAts && atsResult && (
        <div className="tool-section">
          <h3 className="font-semibold flex items-center gap-2"><GraduationCap className="h-4 w-4" /> ATS Score: <span className={cn(atsResult.ats_score >= 80 ? "text-green-500" : atsResult.ats_score >= 60 ? "text-yellow-500" : "text-red-500")}>{atsResult.ats_score}/100</span></h3>
          {atsLoading ? <div className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="h-4 w-4 animate-spin" /> Checking...</div> : (
            <div className="space-y-3 text-sm">
              {atsResult.keyword_matches?.length > 0 && (
                <div>
                  <p className="text-xs text-muted-foreground mb-1">Matching Keywords:</p>
                  <div className="flex flex-wrap gap-1">{atsResult.keyword_matches.map((k: string, i: number) => <span key={i} className="px-2 py-0.5 rounded-full bg-green-500/10 text-green-500 text-[10px]">{k}</span>)}</div>
                </div>
              )}
              {atsResult.missing_keywords?.length > 0 && (
                <div>
                  <p className="text-xs text-muted-foreground mb-1">Missing Keywords:</p>
                  <div className="flex flex-wrap gap-1">{atsResult.missing_keywords.map((k: string, i: number) => <span key={i} className="px-2 py-0.5 rounded-full bg-red-500/10 text-red-500 text-[10px]">{k}</span>)}</div>
                </div>
              )}
              {atsResult.suggestions?.length > 0 && (
                <div>
                  <p className="text-xs text-muted-foreground mb-1">Suggestions:</p>
                  <ul className="list-disc pl-4 text-muted-foreground text-xs space-y-1">
                    {atsResult.suggestions.map((s: string, i: number) => <li key={i}>{s}</li>)}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Auto-apply Modal */}
      {showAutoApplyModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <div className="w-full max-w-lg rounded-xl border bg-card shadow-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold flex items-center gap-2"><Send className="h-4 w-4 text-green-500" /> Auto Apply</h2>
              <button onClick={() => setShowAutoApplyModal(false)} className="p-1 rounded-md hover:bg-accent"><X className="h-4 w-4" /></button>
            </div>
            {autoApplying && (
              <div className="flex items-center gap-3 py-8 justify-center text-muted-foreground">
                <Loader2 className="h-6 w-6 animate-spin" /><span>Applying...</span>
              </div>
            )}
            {applyResult && (
              <>
                <div className={cn("flex items-start gap-3 p-4 rounded-lg border text-sm", applyResult.success ? "bg-green-500/10 border-green-500/30 text-green-500" : "bg-destructive/10 border-destructive/30 text-destructive")}>
                  {applyResult.success ? <CheckCircle2 className="h-5 w-5 flex-shrink-0 mt-0.5" /> : <AlertCircle className="h-5 w-5 flex-shrink-0 mt-0.5" />}
                  <div>
                    <p className="font-medium">{applyResult.success ? "Submitted!" : "Failed"}</p>
                    <p className="text-muted-foreground mt-1">{applyResult.message}</p>
                  </div>
                </div>
                {applyResult.screenshot && (
                  <div>
                    <p className="text-xs text-muted-foreground mb-2">Confirmation screenshot:</p>
                    <img src={`data:image/png;base64,${applyResult.screenshot}`} alt="Confirmation" className="w-full rounded-lg border" />
                  </div>
                )}
                <button onClick={() => setShowAutoApplyModal(false)} className="w-full px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90">Done</button>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
