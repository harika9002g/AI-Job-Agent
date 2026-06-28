# AI Job Auto Apply

Automatically generate tailored resumes and cover letters, then submit job applications via browser automation.

## Prerequisites

- Python 3.11+
- Node.js 18+
- An Anthropic API key

## Setup

### 1. Environment

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Backend

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

### 3. Frontend

```bash
cd frontend
npm install
```

## Running

Start both servers in separate terminals:

```bash
# Terminal 1 — backend (from /backend)
uvicorn main:app --reload --port 8000

# Terminal 2 — frontend (from /frontend)
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Application Pipeline

```
1. Profile   → Upload PDF resume → parsed once into structured profile
2. Jobs      → Paste job URL → Add to queue
3. Jobs      → Click Analyze → AI scores match (0–100%), identifies gaps
4. Apply     → Click Generate → AI tailors resume + writes cover letter
5. Apply     → Click Submit → Browser bot fills and submits the application
```

## Project Structure

```
backend/
  main.py                     FastAPI entry point
  config.py                   Settings (API keys)
  database.py                 SQLite via SQLAlchemy
  models/
    db_models.py              ApplicantProfile, Job, Application tables
    schemas.py                Pydantic response schemas
  api/
    profile.py                Upload PDF, view/edit profile
    jobs.py                   Add jobs, run match analysis
    applications.py           Generate materials, submit
  services/
    pdf_parser.py             PDF → structured profile via Claude
    ai/
      base.py                 Shared Claude client
      match_analyzer.py       Step 1: score job fit
      resume_tailor.py        Step 2: rewrite resume for the job
      cover_letter.py         Step 3: generate cover letter
    automation/
      base.py                 ATSBot abstract class (extend for new ATS)
      linkedin.py             LinkedIn Easy Apply bot
      generic.py              Generic career page bot

frontend/
  src/app/
    page.tsx                  Home / landing
    profile/page.tsx          Upload resume, view parsed profile
    jobs/page.tsx             Add jobs, trigger analysis
    applications/page.tsx     Generate materials, submit, preview
  src/components/
    Nav.tsx                   Top navigation
  src/lib/api.ts              All backend API calls + TypeScript types
```

## Adding a New ATS (e.g. Workday, Greenhouse)

1. Create `backend/services/automation/workday.py`
2. Subclass `ATSBot` and implement `apply()`
3. Update `_detect_ats()` in `api/jobs.py` to detect the URL pattern
4. Import and use the new bot in `api/applications.py`
