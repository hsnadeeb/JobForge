const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getToken(): string {
  if (typeof window === "undefined") return "";
  return localStorage.getItem("jobforge-token") || "";
}

export function setToken(token: string) {
  localStorage.setItem("jobforge-token", token);
}

export function clearToken() {
  localStorage.removeItem("jobforge-token");
}

export function isAuthenticated(): boolean {
  return !!getToken();
}

export async function apiFetch<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}/api/v1${path}`, {
    headers: { ...headers, ...(options?.headers as Record<string, string>) },
    ...options,
  });
  if (!res.ok) {
    const error = await res.text();
    if (res.status === 401) clearToken();
    throw new Error(error || res.statusText);
  }
  return res.json();
}

export async function apiUpload<T>(
  path: string,
  formData: FormData
): Promise<T> {
  const headers: Record<string, string> = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}/api/v1${path}`, {
    method: "POST",
    headers,
    body: formData,
  });
  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || res.statusText);
  }
  return res.json();
}

export interface Job {
  id: number;
  source: string;
  title: string;
  company: string;
  location: string;
  description: string;
  url: string;
  job_type: string;
  salary: string;
  is_remote: boolean;
  date_posted: string | null;
  skills: string;
  match_score: number;
  match_reasoning: string;
  created_at: string;
  is_bookmarked?: boolean;
}

export interface Profile {
  id: number;
  full_name: string;
  email: string;
  phone: string;
  summary: string;
  skills: string;
  experience: string;
  education: string;
  seniority: string;
  target_role: string;
  target_salary_min: number;
  target_salary_max: number;
  preferred_locations: string;
  open_to_remote: boolean;
  created_at: string;
  updated_at: string;
}

export interface Application {
  id: number;
  job_id: number;
  job_title?: string;
  job_company?: string;
  job_url?: string;
  status: string;
  tailored_resume_path: string;
  cover_letter: string;
  notes: string;
  interview_date?: string;
  interview_type?: string;
  offer_details?: string;
  salary_offered?: string;
  rejection_reason?: string;
  created_at: string;
  updated_at: string;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  created_at: string;
}

export interface Notification {
  id: number;
  type: string;
  title: string;
  message: string;
  link: string;
  is_read: boolean;
  created_at: string;
}

export interface InterviewQuestion {
  id: number;
  job_id: number;
  question: string;
  answer: string;
  category: string;
  difficulty: string;
  created_at: string;
}

export interface SkillGap {
  id: number;
  skill: string;
  category: string;
  importance: string;
  has_skill: number;
  resources: string;
}

export interface SkillGapAnalysis {
  job_id: number;
  job_title: string;
  company: string;
  match_score: number;
  gaps: SkillGap[];
  recommended_courses: string[];
}

export interface CompanyInfo {
  id: number;
  name: string;
  website: string;
  industry: string;
  size: string;
  founded: string;
  headquarters: string;
  description: string;
  culture: string;
  reviews_summary: string;
  rating: number;
  logo_url: string;
  careers_url: string;
  linkedin_url: string;
  glassdoor_rating: number;
}

export interface SalaryInsight {
  job_title: string;
  company: string;
  location: string;
  salary_range: string;
  market_min: number;
  market_max: number;
  market_median: number;
  experience_level: string;
  negotiation_tips: string;
  source: string;
}

// Auth
export async function signup(data: { email: string; password: string; full_name?: string }): Promise<{ access_token: string; user: User }> {
  return apiFetch("/auth/signup", { method: "POST", body: JSON.stringify(data) });
}

export async function login(data: { email: string; password: string }): Promise<{ access_token: string; user: User }> {
  return apiFetch("/auth/login", { method: "POST", body: JSON.stringify(data) });
}

export async function getMe(): Promise<User> {
  return apiFetch("/auth/me");
}

// Resume
export async function getProfile(): Promise<Profile> {
  return apiFetch<Profile>("/resume/profile");
}

export async function updateProfile(data: Partial<Profile>): Promise<Profile> {
  return apiFetch("/resume/profile", { method: "PUT", body: JSON.stringify(data) });
}

export async function uploadResume(file: File): Promise<{
  id: number;
  full_name: string;
  email: string;
  summary: string;
  skills: string[];
  seniority: string;
  created_at: string;
}> {
  const formData = new FormData();
  formData.append("file", file);
  return apiUpload("/resume/upload", formData);
}

// Jobs
export async function getJobs(params?: {
  search?: string;
  min_score?: number;
  skip?: number;
  limit?: number;
  status?: string;
  source?: string;
  remote?: boolean;
  sort?: string;
}): Promise<Job[]> {
  const query = new URLSearchParams();
  if (params?.search) query.set("search", params.search);
  if (params?.min_score) query.set("min_score", String(params.min_score));
  if (params?.skip) query.set("skip", String(params.skip));
  if (params?.limit) query.set("limit", String(params.limit));
  if (params?.status) query.set("status", params.status);
  if (params?.source) query.set("source", params.source);
  if (params?.remote !== undefined) query.set("remote", String(params.remote));
  if (params?.sort) query.set("sort", params.sort);
  const qs = query.toString();
  return apiFetch<Job[]>(`/jobs${qs ? `?${qs}` : ""}`);
}

export async function getJob(id: number): Promise<Job> {
  return apiFetch<Job>(`/jobs/${id}`);
}

export async function searchJobs(data: {
  search_term: string;
  location?: string;
  is_remote?: boolean;
  results_wanted?: number;
  hours_old?: number;
  sites?: string[];
}): Promise<{ message: string; count: number }> {
  return apiFetch("/jobs/search", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getJobStats(): Promise<{
  total_jobs: number;
  jobs_this_week: number;
  jobs_this_month: number;
  matched_jobs: number;
  average_match_score: number;
  application_counts: Record<string, number>;
  top_companies: { name: string; count: number }[];
  top_sources: { name: string; count: number }[];
}> {
  return apiFetch("/jobs/stats");
}

// Matching
export async function matchAllJobs(): Promise<{ message: string }> {
  return apiFetch("/matching/all", { method: "POST" });
}

export async function matchSingleJob(jobId: number): Promise<{ score: number; reasoning: string }> {
  return apiFetch(`/matching/jobs/${jobId}`, { method: "POST" });
}

// Tools
export async function tailorResume(jobId: number): Promise<{ message: string; text: string; file: string }> {
  return apiFetch("/tools/tailor", {
    method: "POST",
    body: JSON.stringify({ job_id: jobId }),
  });
}

export async function generateCoverLetter(jobId: number): Promise<{ cover_letter: string }> {
  return apiFetch("/tools/cover-letter", {
    method: "POST",
    body: JSON.stringify({ job_id: jobId }),
  });
}

export async function getInterviewQuestions(jobId: number): Promise<InterviewQuestion[]> {
  return apiFetch(`/tools/interview-questions/${jobId}`);
}

export async function generateInterviewQuestions(jobId: number): Promise<InterviewQuestion[]> {
  return apiFetch("/tools/interview-questions", {
    method: "POST",
    body: JSON.stringify({ job_id: jobId }),
  });
}

export async function getSkillGapAnalysis(jobId: number): Promise<SkillGapAnalysis> {
  return apiFetch(`/tools/skill-gaps/${jobId}`);
}

export async function generateSkillGapAnalysis(jobId: number): Promise<SkillGapAnalysis> {
  return apiFetch(`/tools/skill-gaps/${jobId}`, { method: "POST" });
}

export async function getSalaryInsight(jobId: number): Promise<SalaryInsight> {
  return apiFetch(`/tools/salary-insight/${jobId}`, { method: "POST" });
}

export async function getCompanyResearch(companyName: string): Promise<CompanyInfo> {
  return apiFetch(`/tools/company-research/${encodeURIComponent(companyName)}`, { method: "POST" });
}

export async function checkAtsScore(jobId: number): Promise<{
  job_id: number;
  ats_score: number;
  keyword_matches: string[];
  missing_keywords: string[];
  formatting_issues: string[];
  suggestions: string[];
}> {
  return apiFetch(`/tools/ats-check?job_id=${jobId}`, { method: "POST" });
}

// Applications
export async function getApplications(): Promise<Application[]> {
  return apiFetch<Application[]>("/applications");
}

export async function getKanbanBoard(): Promise<Record<string, any[]>> {
  return apiFetch("/applications/kanban");
}

export async function getApplicationTimeline(): Promise<any[]> {
  return apiFetch("/applications/timeline");
}

export async function updateApplicationStatus(jobId: number, status: string): Promise<any> {
  return apiFetch(`/applications/${jobId}/status`, {
    method: "PUT",
    body: JSON.stringify({ status }),
  });
}

export async function updateApplicationDetails(jobId: number, data: Record<string, string>): Promise<any> {
  return apiFetch(`/applications/${jobId}/details`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

// Credentials & Auto-apply
export async function saveCredentials(site: string, email: string, password: string): Promise<{ message: string }> {
  return apiFetch("/auto-apply/credentials", {
    method: "POST",
    body: JSON.stringify({ site, email, password }),
  });
}

export async function autoApply(jobId: number, site = "linkedin"): Promise<{ success: boolean; message: string; screenshot: string | null }> {
  return apiFetch("/auto-apply/apply", {
    method: "POST",
    body: JSON.stringify({ job_id: jobId, site }),
  });
}

export async function quickApply(jobId: number, site = "linkedin"): Promise<{ success: boolean; message: string }> {
  return apiFetch("/auto-apply/quick-apply", {
    method: "POST",
    body: JSON.stringify({ job_id: jobId, site }),
  });
}

// Notifications
export async function getNotifications(): Promise<Notification[]> {
  return apiFetch("/notifications");
}

export async function getUnreadCount(): Promise<{ count: number }> {
  return apiFetch("/notifications/unread-count");
}

export async function markNotificationRead(id: number): Promise<void> {
  return apiFetch(`/notifications/${id}/read`, { method: "PUT" });
}

export async function markAllNotificationsRead(): Promise<void> {
  return apiFetch("/notifications/read-all", { method: "PUT" });
}

// Comparison
export async function compareJobs(jobIds: number[]): Promise<{ jobs: any[]; count: number }> {
  return apiFetch("/compare", {
    method: "POST",
    body: JSON.stringify({ job_ids: jobIds }),
  });
}

// Saved Searches
export async function getSavedSearches(): Promise<any[]> {
  return apiFetch("/saved-searches");
}

export async function createSavedSearch(data: any): Promise<any> {
  return apiFetch("/saved-searches", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function deleteSavedSearch(id: number): Promise<void> {
  return apiFetch(`/saved-searches/${id}`, { method: "DELETE" });
}

// Export
export function getExportUrl(format: string): string {
  const token = getToken();
  const base = `${API_BASE}/api/v1/export`;
  const url = `${base}/${format}`;
  return token ? `${url}?token=${token}` : url;
}
