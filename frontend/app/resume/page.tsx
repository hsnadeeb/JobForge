"use client";

import { useEffect, useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import {
  Upload,
  FileText,
  CheckCircle2,
  Loader2,
  AlertCircle,
  Sparkles,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { getProfile, uploadResume, type Profile } from "@/lib/api";

export default function ResumePage() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    getProfile()
      .then(setProfile)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    const ext = file.name.split(".").pop()?.toLowerCase();
    if (ext !== "pdf" && ext !== "docx") {
      setError("Only PDF and DOCX files are supported.");
      return;
    }

    setUploading(true);
    setError("");
    setSuccess(false);

    try {
      const result = await uploadResume(file);
      setSuccess(true);
      const prof = await getProfile();
      setProfile(prof);
    } catch (e: any) {
      setError(e.message || "Upload failed. Is the backend running?");
    } finally {
      setUploading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "application/pdf": [".pdf"],
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [
        ".docx",
      ],
    },
    maxFiles: 1,
    disabled: uploading,
  });

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Resume</h1>
        <p className="text-muted-foreground mt-1">
          Upload your resume to enable AI-powered job matching
        </p>
      </div>

      <div
        {...getRootProps()}
        className={cn(
          "relative p-12 rounded-xl border-2 border-dashed transition-all cursor-pointer text-center",
          isDragActive
            ? "border-primary bg-primary/5"
            : "border-border hover:border-primary/50 hover:bg-accent/50",
          uploading && "pointer-events-none opacity-50"
        )}
      >
        <input {...getInputProps()} />
        {uploading ? (
          <div className="flex flex-col items-center gap-3">
            <Loader2 className="h-10 w-10 animate-spin text-primary" />
            <p className="text-sm text-muted-foreground">
              Analyzing your resume with AI...
            </p>
          </div>
        ) : success ? (
          <div className="flex flex-col items-center gap-3">
            <CheckCircle2 className="h-10 w-10 text-green-500" />
            <p className="text-sm font-medium">Resume uploaded successfully!</p>
            <p className="text-xs text-muted-foreground">
              Drop another file to re-upload
            </p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-3">
            <Upload className="h-10 w-10 text-muted-foreground" />
            <p className="text-sm font-medium">
              {isDragActive
                ? "Drop your resume here"
                : "Drag & drop your resume here"}
            </p>
            <p className="text-xs text-muted-foreground">
              PDF or DOCX, up to 10MB
            </p>
          </div>
        )}
      </div>

      {error && (
        <div className="flex items-center gap-2 p-4 rounded-lg bg-destructive/10 border border-destructive/30 text-destructive text-sm">
          <AlertCircle className="h-4 w-4 flex-shrink-0" />
          {error}
        </div>
      )}

      {profile && (
        <div className="space-y-6">
          <h2 className="text-xl font-semibold flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            Extracted Profile
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 rounded-xl border bg-card">
              <label className="text-xs text-muted-foreground uppercase tracking-wider">
                Name
              </label>
              <p className="font-medium mt-1">
                {profile.full_name || "Not detected"}
              </p>
            </div>
            <div className="p-4 rounded-xl border bg-card">
              <label className="text-xs text-muted-foreground uppercase tracking-wider">
                Email
              </label>
              <p className="font-medium mt-1">
                {profile.email || "Not detected"}
              </p>
            </div>
            <div className="p-4 rounded-xl border bg-card">
              <label className="text-xs text-muted-foreground uppercase tracking-wider">
                Seniority
              </label>
              <p className="font-medium mt-1 capitalize">
                {profile.seniority || "Not detected"}
              </p>
            </div>
            <div className="p-4 rounded-xl border bg-card">
              <label className="text-xs text-muted-foreground uppercase tracking-wider">
                Phone
              </label>
              <p className="font-medium mt-1">
                {profile.phone || "Not detected"}
              </p>
            </div>
          </div>

          <div className="p-4 rounded-xl border bg-card">
            <label className="text-xs text-muted-foreground uppercase tracking-wider">
              Summary
            </label>
            <p className="text-sm mt-1">
              {profile.summary || "No summary extracted"}
            </p>
          </div>

          <div className="p-4 rounded-xl border bg-card">
            <label className="text-xs text-muted-foreground uppercase tracking-wider">
              Skills
            </label>
            <div className="flex flex-wrap gap-2 mt-2">
              {(() => {
                try {
                  const skills = JSON.parse(profile.skills || "[]");
                  return skills.length > 0
                    ? skills.map((s: string, i: number) => (
                        <span
                          key={i}
                          className="px-2.5 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium"
                        >
                          {s}
                        </span>
                      ))
                    : [<span key="none" className="text-sm text-muted-foreground">No skills detected</span>];
                } catch {
                  return <span className="text-sm text-muted-foreground">{profile.skills}</span>;
                }
              })()}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
