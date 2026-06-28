import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export default api;

// --- Types ---

export interface ExperienceEntry {
  company: string;
  title: string;
  start_date: string;
  end_date: string | null;
  bullets: string[];
}

export interface EducationEntry {
  institution: string;
  degree: string;
  field: string | null;
  graduation_year: string | null;
}

export interface Profile {
  id: number;
  name: string;
  email: string;
  phone: string | null;
  location: string | null;
  summary: string | null;
  skills: string[];
  experience: ExperienceEntry[];
  education: EducationEntry[];
  created_at: string;
  updated_at: string;
}

export interface MatchAnalysis {
  score: number;
  matched_skills: string[];
  missing_skills: string[];
  strengths: string[];
  gaps: string[];
  recommendation: string;
}

export interface Job {
  id: number;
  url: string;
  title: string | null;
  company: string | null;
  description: string | null;
  ats_type: string;
  match_score: number | null;
  match_analysis: MatchAnalysis | null;
  status: string;
  created_at: string;
}

export interface Application {
  id: number;
  job_id: number;
  profile_id: number;
  tailored_resume: string | null;
  cover_letter: string | null;
  status: string;
  notes: string | null;
  applied_at: string | null;
  created_at: string;
}

// --- Profile endpoints ---
export const uploadResume = (file: File) => {
  const form = new FormData();
  form.append("file", file);
  return api.post<Profile>("/profile/upload", form);
};

export const getProfiles = () => api.get<Profile[]>("/profile/");
export const updateProfile = (id: number, data: Partial<Profile>) =>
  api.put<Profile>(`/profile/${id}`, data);

// --- Job endpoints ---
export const addJob = (url: string, description?: string, title?: string, company?: string) =>
  api.post<Job>("/jobs/", { url, description, title, company });
export const getJobs = () => api.get<Job[]>("/jobs/");
export const analyzeJob = (jobId: number, profileId: number) =>
  api.post<Job>(`/jobs/${jobId}/analyze?profile_id=${profileId}`);

// --- Application endpoints ---
export const generateApplication = (jobId: number, profileId: number) =>
  api.post<Application>(`/applications/generate?job_id=${jobId}&profile_id=${profileId}`);
export const submitApplication = (applicationId: number) =>
  api.post<Application>(`/applications/${applicationId}/submit`);
export const getApplications = () => api.get<Application[]>("/applications/");
