"use client";

import { useState, useEffect } from "react";
import {
  getApplications,
  getJobs,
  getProfiles,
  generateApplication,
  submitApplication,
  type Application,
  type Job,
  type Profile,
} from "@/lib/api";

export default function ApplicationsPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [message, setMessage] = useState("");
  const [expanded, setExpanded] = useState<number | null>(null);

  useEffect(() => {
    getApplications().then((r) => setApplications(r.data));
    getJobs().then((r) => setJobs(r.data));
    getProfiles().then((r) => setProfiles(r.data));
  }, []);

  const analyzedJobs = jobs.filter((j) => j.status === "analyzed");

  async function handleGenerate(jobId: number) {
    if (!profiles[0]) return setMessage("Upload a profile first.");
    setMessage("Generating tailored resume and cover letter...");
    try {
      const res = await generateApplication(jobId, profiles[0].id);
      setApplications((prev) => [res.data, ...prev]);
      setMessage("Application materials generated.");
    } catch {
      setMessage("Generation failed.");
    }
  }

  async function handleSubmit(appId: number) {
    setMessage("Launching browser bot...");
    try {
      const res = await submitApplication(appId);
      setApplications((prev) => prev.map((a) => (a.id === appId ? res.data : a)));
      setMessage(res.data.notes || "Done.");
    } catch {
      setMessage("Submission failed.");
    }
  }

  const jobMap = Object.fromEntries(jobs.map((j) => [j.id, j]));

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Applications</h1>

      {analyzedJobs.length > 0 && (
        <div className="mb-6 bg-white border rounded-lg p-4">
          <p className="text-sm font-medium mb-3">Ready to generate ({analyzedJobs.length} analyzed jobs)</p>
          <div className="space-y-2">
            {analyzedJobs.map((job) => (
              <div key={job.id} className="flex items-center justify-between">
                <span className="text-sm text-gray-700">
                  {job.title || job.url} — {(job.match_score! * 100).toFixed(0)}% match
                </span>
                <button
                  onClick={() => handleGenerate(job.id)}
                  className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700"
                >
                  Generate
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {message && <p className="text-sm text-gray-500 mb-4">{message}</p>}

      <div className="space-y-3">
        {applications.map((app) => {
          const job = jobMap[app.job_id];
          return (
            <div key={app.id} className="bg-white border rounded-lg p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-sm">{job?.title || `Job #${app.job_id}`}</p>
                  <p className="text-xs text-gray-400">{job?.company}</p>
                </div>
                <div className="flex gap-2 items-center">
                  <span
                    className={`text-xs px-2 py-1 rounded ${
                      app.status === "submitted"
                        ? "bg-green-100 text-green-700"
                        : app.status === "failed"
                        ? "bg-red-100 text-red-700"
                        : "bg-yellow-100 text-yellow-700"
                    }`}
                  >
                    {app.status}
                  </span>
                  {app.status === "ready" && (
                    <button
                      onClick={() => handleSubmit(app.id)}
                      className="text-xs border px-2 py-1 rounded hover:bg-gray-50"
                    >
                      Submit
                    </button>
                  )}
                  <button
                    onClick={() => setExpanded(expanded === app.id ? null : app.id)}
                    className="text-xs text-blue-600 hover:underline"
                  >
                    {expanded === app.id ? "Hide" : "Preview"}
                  </button>
                </div>
              </div>

              {expanded === app.id && (
                <div className="mt-4 space-y-4">
                  <div>
                    <p className="text-xs font-medium text-gray-400 uppercase mb-1">Cover Letter</p>
                    <pre className="text-xs bg-gray-50 p-3 rounded whitespace-pre-wrap">{app.cover_letter}</pre>
                  </div>
                  <div>
                    <p className="text-xs font-medium text-gray-400 uppercase mb-1">Tailored Resume</p>
                    <pre className="text-xs bg-gray-50 p-3 rounded whitespace-pre-wrap">{app.tailored_resume}</pre>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
