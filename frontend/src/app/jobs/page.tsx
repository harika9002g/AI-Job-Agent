"use client";

import { useState, useEffect } from "react";
import { addJob, getJobs, analyzeJob, getProfiles, type Job, type Profile } from "@/lib/api";

export default function JobsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [url, setUrl] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    getJobs().then((r) => setJobs(r.data));
    getProfiles().then((r) => setProfiles(r.data));
  }, []);

  async function handleAdd() {
    if (!url.trim()) return;
    if (!description.trim()) return setMessage("Paste the job description before adding.");
    setLoading(true);
    try {
      const res = await addJob(url.trim(), description.trim());
      setJobs((prev) => [res.data, ...prev]);
      setUrl("");
      setDescription("");
      setMessage("Job added.");
    } catch (e: any) {
      setMessage(e.response?.data?.detail || "Failed to add job.");
    } finally {
      setLoading(false);
    }
  }

  async function handleAnalyze(jobId: number) {
    if (!profiles[0]) return setMessage("Upload a profile first.");
    setMessage(`Analyzing job ${jobId}...`);
    try {
      const res = await analyzeJob(jobId, profiles[0].id);
      setJobs((prev) => prev.map((j) => (j.id === jobId ? res.data : j)));
      setMessage("Analysis complete.");
    } catch {
      setMessage("Analysis failed.");
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Job Queue</h1>

      <div className="mb-6 bg-white border rounded-lg p-4 space-y-3">
        <input
          className="w-full border rounded-lg px-4 py-2 text-sm"
          placeholder="Paste a LinkedIn or company job URL…"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <textarea
          className="w-full border rounded-lg px-4 py-2 text-sm h-32 resize-none"
          placeholder="Paste the full job description here (required for match analysis)…"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />
        <button
          onClick={handleAdd}
          disabled={loading}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50"
        >
          Add Job
        </button>
      </div>

      {message && <p className="text-sm text-gray-500 mb-4">{message}</p>}

      <div className="space-y-3">
        {jobs.map((job) => (
          <div key={job.id} className="bg-white border rounded-lg p-4 flex items-start gap-4">
            <div className="flex-1 min-w-0">
              <p className="font-medium text-sm truncate">{job.title || job.url}</p>
              <p className="text-xs text-gray-400">{job.company || "Company unknown"} · {job.ats_type}</p>
              {job.match_analysis && (
                <div className="mt-2 text-xs text-gray-600">
                  <span className="font-medium">Match: </span>
                  {(job.match_score! * 100).toFixed(0)}% — {job.match_analysis.recommendation}
                </div>
              )}
            </div>
            <div className="flex gap-2 shrink-0">
              <span
                className={`text-xs px-2 py-1 rounded ${
                  job.status === "applied"
                    ? "bg-green-100 text-green-700"
                    : job.status === "analyzed"
                    ? "bg-yellow-100 text-yellow-700"
                    : "bg-gray-100 text-gray-500"
                }`}
              >
                {job.status}
              </span>
              {job.status === "pending" && (
                <button
                  onClick={() => handleAnalyze(job.id)}
                  className="text-xs border px-2 py-1 rounded hover:bg-gray-50"
                >
                  Analyze
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
