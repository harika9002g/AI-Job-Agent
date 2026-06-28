"use client";

import { useState, useEffect } from "react";
import { getProfiles, uploadResume, type Profile } from "@/lib/api";

export default function ProfilePage() {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    getProfiles().then((res) => {
      if (res.data.length > 0) setProfile(res.data[0]);
    });
  }, []);

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setMessage("Parsing resume with AI...");
    try {
      const res = await uploadResume(file);
      setProfile(res.data);
      setMessage("Resume parsed and profile saved.");
    } catch {
      setMessage("Upload failed. Check the backend is running.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Your Profile</h1>

      <div className="mb-6 p-4 bg-white border rounded-lg">
        <label className="block font-medium mb-2">Upload Resume (PDF)</label>
        <input type="file" accept=".pdf" onChange={handleUpload} disabled={loading} />
        {message && <p className="mt-2 text-sm text-gray-500">{message}</p>}
      </div>

      {profile && (
        <div className="bg-white border rounded-lg p-6 space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-gray-400 uppercase">Name</p>
              <p className="font-medium">{profile.name}</p>
            </div>
            <div>
              <p className="text-xs text-gray-400 uppercase">Email</p>
              <p>{profile.email}</p>
            </div>
            <div>
              <p className="text-xs text-gray-400 uppercase">Phone</p>
              <p>{profile.phone || "—"}</p>
            </div>
            <div>
              <p className="text-xs text-gray-400 uppercase">Location</p>
              <p>{profile.location || "—"}</p>
            </div>
          </div>

          <div>
            <p className="text-xs text-gray-400 uppercase mb-1">Summary</p>
            <p className="text-sm">{profile.summary || "—"}</p>
          </div>

          <div>
            <p className="text-xs text-gray-400 uppercase mb-1">Skills</p>
            <div className="flex flex-wrap gap-2">
              {profile.skills.map((s) => (
                <span key={s} className="bg-blue-50 text-blue-700 text-xs px-2 py-1 rounded">
                  {s}
                </span>
              ))}
            </div>
          </div>

          <div>
            <p className="text-xs text-gray-400 uppercase mb-2">Experience</p>
            {profile.experience.map((exp, i) => (
              <div key={i} className="mb-3">
                <p className="font-medium text-sm">
                  {exp.title} — {exp.company}
                </p>
                <p className="text-xs text-gray-400">
                  {exp.start_date} – {exp.end_date ?? "Present"}
                </p>
                <ul className="list-disc list-inside text-sm text-gray-600 mt-1">
                  {exp.bullets.map((b, j) => (
                    <li key={j}>{b}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
