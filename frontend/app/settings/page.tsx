"use client";

import { useEffect, useState } from "react";
import {
  Shield,
  Eye,
  EyeOff,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Download,
  User,
  Target,
} from "lucide-react";
import { saveCredentials, getProfile, updateProfile, getExportUrl, type Profile } from "@/lib/api";

export default function SettingsPage() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [linkedinEmail, setLinkedinEmail] = useState("");
  const [linkedinPassword, setLinkedinPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [saving, setSaving] = useState(false);
  const [savingProfile, setSavingProfile] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const [targetRole, setTargetRole] = useState("");
  const [targetSalaryMin, setTargetSalaryMin] = useState(0);
  const [targetSalaryMax, setTargetSalaryMax] = useState(0);
  const [preferredLocations, setPreferredLocations] = useState("");
  const [openToRemote, setOpenToRemote] = useState(true);

  useEffect(() => {
    getProfile()
      .then((p) => {
        setProfile(p);
        setTargetRole(p.target_role || "");
        setTargetSalaryMin(p.target_salary_min || 0);
        setTargetSalaryMax(p.target_salary_max || 0);
        setPreferredLocations(p.preferred_locations || "");
        setOpenToRemote(p.open_to_remote);
      })
      .catch(() => {});
  }, []);

  async function handleSaveLinkedin() {
    if (!linkedinEmail || !linkedinPassword) {
      setMessage({ type: "error", text: "Both email and password are required." });
      return;
    }
    setSaving(true);
    setMessage(null);
    try {
      const res = await saveCredentials("linkedin", linkedinEmail, linkedinPassword);
      setMessage({ type: "success", text: res.message });
    } catch (e: any) {
      setMessage({ type: "error", text: e.message || "Failed to save credentials." });
    } finally {
      setSaving(false);
    }
  }

  async function handleSaveProfile() {
    setSavingProfile(true);
    setMessage(null);
    try {
      await updateProfile({
        target_role: targetRole,
        target_salary_min: targetSalaryMin,
        target_salary_max: targetSalaryMax,
        preferred_locations: preferredLocations,
        open_to_remote: openToRemote,
      });
      setMessage({ type: "success", text: "Profile preferences saved!" });
    } catch (e: any) {
      setMessage({ type: "error", text: e.message || "Failed to save profile." });
    } finally {
      setSavingProfile(false);
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Settings</h1>
        <p className="text-muted-foreground mt-1">Manage your preferences and credentials</p>
      </div>

      {message && (
        <div className={`flex items-center gap-2 p-4 rounded-lg border text-sm ${message.type === "success" ? "bg-green-500/10 border-green-500/30 text-green-500" : "bg-destructive/10 border-destructive/30 text-destructive"}`}>
          {message.type === "success" ? <CheckCircle2 className="h-4 w-4 flex-shrink-0" /> : <AlertCircle className="h-4 w-4 flex-shrink-0" />}
          {message.text}
        </div>
      )}

      {/* Profile Preferences */}
      <div className="rounded-xl border bg-card p-6 space-y-5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-green-500/10">
            <Target className="h-5 w-5 text-green-500" />
          </div>
          <div>
            <h2 className="text-lg font-semibold">Job Preferences</h2>
            <p className="text-sm text-muted-foreground">Set your target role and salary expectations</p>
          </div>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Target Role</label>
            <input type="text" value={targetRole} onChange={(e) => setTargetRole(e.target.value)} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" placeholder="e.g. Senior Software Engineer" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Min Salary (USD)</label>
              <input type="number" value={targetSalaryMin} onChange={(e) => setTargetSalaryMin(Number(e.target.value))} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
            <div>
              <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Max Salary (USD)</label>
              <input type="number" value={targetSalaryMax} onChange={(e) => setTargetSalaryMax(Number(e.target.value))} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" />
            </div>
          </div>
          <div>
            <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Preferred Locations (comma separated)</label>
            <input type="text" value={preferredLocations} onChange={(e) => setPreferredLocations(e.target.value)} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" placeholder="e.g. San Francisco, New York, Remote" />
          </div>
          <label className="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" checked={openToRemote} onChange={(e) => setOpenToRemote(e.target.checked)} className="rounded border-border" />
            <span className="text-sm">Open to remote positions</span>
          </label>

          <button onClick={handleSaveProfile} disabled={savingProfile} className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-50">
            {savingProfile ? <Loader2 className="h-4 w-4 animate-spin" /> : <Target className="h-4 w-4" />}
            {savingProfile ? "Saving..." : "Save Preferences"}
          </button>
        </div>
      </div>

      {/* LinkedIn Credentials */}
      <div className="rounded-xl border bg-card p-6 space-y-5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-blue-500/10">
            <Shield className="h-5 w-5 text-blue-500" />
          </div>
          <div>
            <h2 className="text-lg font-semibold">LinkedIn</h2>
            <p className="text-sm text-muted-foreground">Credentials are encrypted at rest</p>
          </div>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Email / Phone</label>
            <input type="email" value={linkedinEmail} onChange={(e) => setLinkedinEmail(e.target.value)} className="w-full px-3 py-2 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" placeholder="you@email.com" />
          </div>
          <div>
            <label className="block text-xs text-muted-foreground uppercase tracking-wider mb-1.5">Password</label>
            <div className="relative">
              <input type={showPassword ? "text" : "password"} value={linkedinPassword} onChange={(e) => setLinkedinPassword(e.target.value)} className="w-full px-3 py-2 pr-10 rounded-lg border border-border bg-background text-sm focus:outline-none focus:ring-2 focus:ring-primary/30" placeholder="••••••••" />
              <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground">
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
          </div>
          <button onClick={handleSaveLinkedin} disabled={saving} className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-50">
            {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Shield className="h-4 w-4" />}
            {saving ? "Saving..." : "Save LinkedIn Credentials"}
          </button>
        </div>

        <div className="p-4 rounded-lg bg-muted/50 border border-border text-xs text-muted-foreground space-y-1">
          <p className="font-medium text-foreground">Security Notes</p>
          <p>• Credentials are encrypted with Fernet (AES-128-CBC) before storage</p>
          <p>• Only used when you trigger an auto-apply action</p>
          <p>• Your password is never logged or exposed in API responses</p>
        </div>
      </div>

      {/* Export */}
      <div className="rounded-xl border bg-card p-6 space-y-5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-purple-500/10">
            <Download className="h-5 w-5 text-purple-500" />
          </div>
          <div>
            <h2 className="text-lg font-semibold">Export Data</h2>
            <p className="text-sm text-muted-foreground">Download your job search data</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <a
            href={getExportUrl("jobs/csv")}
            download
            className="flex items-center justify-center gap-2 px-4 py-3 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors"
          >
            <Download className="h-4 w-4" /> Jobs CSV
          </a>
          <a
            href={getExportUrl("jobs/json")}
            download
            className="flex items-center justify-center gap-2 px-4 py-3 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors"
          >
            <Download className="h-4 w-4" /> Jobs JSON
          </a>
          <a
            href={getExportUrl("applications/csv")}
            download
            className="flex items-center justify-center gap-2 px-4 py-3 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors"
          >
            <Download className="h-4 w-4" /> Apps CSV
          </a>
          <a
            href={getExportUrl("full")}
            download
            className="flex items-center justify-center gap-2 px-4 py-3 rounded-lg border border-border text-sm font-medium hover:bg-accent transition-colors"
          >
            <Download className="h-4 w-4" /> Full Backup
          </a>
        </div>
      </div>
    </div>
  );
}
