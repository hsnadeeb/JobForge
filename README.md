# JobForge

**AI-powered job hunting tool** — upload your resume, discover jobs, get match scores, tailor resumes, and generate cover letters. Built for personal use. Self-hosted with Docker.

## Features

- **Resume Upload & Parsing** — Upload PDF/DOCX. AI extracts skills, experience, education, seniority.
- **Job Search** — Search LinkedIn, Indeed, Google Jobs, Glassdoor via [JobSpy](https://github.com/Bunsly/JobSpy).
- **AI Job Matching** — Each job gets a 0–100 match score with reasoning against your profile.
- **Resume Tailoring** — Generate a customized resume version for a specific job (exported as PDF).
- **Cover Letters** — Short, professional cover letters generated per job.
- **Application Tracker** — Track status: Saved → Applied → Interview → Offer → Rejected.
- **Auto-Search** — Background job discovery every few hours (APScheduler).
- **Dark Mode** — Clean, modern UI with dark theme by default.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 15 (App Router) + TypeScript + Tailwind CSS |
| Backend | FastAPI + Python 3.12 + SQLAlchemy |
| Database | SQLite (zero config, personal use) |
| AI | Google Gemini (free) or OpenAI |
| Job Ingestion | [JobSpy](https://github.com/Bunsly/JobSpy) |
| PDF | pypdf + python-docx + reportlab |
| Scheduler | APScheduler |
| Deployment | Docker Compose |

## Quick Start

### 1. Get an AI API Key (Required for AI features)

**Google Gemini (free, recommended):**
1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Click "Get API key" → Create API key
3. Copy the key

**OpenAI (paid alternative):**
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key

### 2. Set up Environment

```bash
# Copy the env template
cp .env.example .env

# Edit .env and add your AI API key
# For Gemini:
AI_PROVIDER=google
AI_MODEL=gemini-2.0-flash
GEMINI_API_KEY=your_key_here

# Or for OpenAI:
# AI_PROVIDER=openai
# AI_MODEL=gpt-4o-mini
# OPENAI_API_KEY=your_key_here
```

### 3. Run with Docker (production)

```bash
docker compose up
```

Then open **http://localhost:3000**

### 4. Run without Docker (development)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Then open **http://localhost:3000**

## API Documentation

Once running, visit **http://localhost:8000/docs** for interactive OpenAPI docs (Swagger UI).

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/resume/upload` | Upload resume (PDF/DOCX) |
| GET | `/api/v1/resume/profile` | Get user profile |
| GET | `/api/v1/jobs` | List discovered jobs |
| GET | `/api/v1/jobs/{id}` | Job detail |
| POST | `/api/v1/jobs/search` | Search new jobs |
| POST | `/api/v1/matching/jobs/{id}` | AI-match a single job |
| POST | `/api/v1/matching/all` | AI-match all jobs |
| POST | `/api/v1/tools/tailor` | Generate tailored resume |
| POST | `/api/v1/tools/cover-letter` | Generate cover letter |
| GET | `/api/v1/applications` | List applications |
| PUT | `/api/v1/applications/{job_id}/status` | Update application status |

## Project Structure

```
JobForge/
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py              # FastAPI entry point
│       ├── database.py           # SQLite setup
│       ├── tasks.py             # Background job scheduler
│       ├── core/config.py       # Environment config
│       ├── models/              # SQLAlchemy models
│       ├── schemas/             # Pydantic schemas
│       ├── crud/                # Database operations
│       ├── services/
│       │   ├── ai.py            # Unified AI (Gemini + OpenAI)
│       │   ├── resume_parser.py # Extract text + AI parsing
│       │   ├── job_search.py    # JobSpy integration
│       │   ├── job_matcher.py   # Match scoring
│       │   ├── resume_tailor.py # Tailoring + PDF export
│       │   └── cover_letter.py  # Cover letter generation
│       └── api/v1/             # REST endpoints
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── app/                     # Next.js pages
│   │   ├── dashboard/           # Stats + recent jobs
│   │   ├── resume/             # Upload + profile view
│   │   └── jobs/               # Job list + detail
│   ├── components/             # UI components
│   └── lib/                    # API client + utils
└── README.md
```

## Usage Guide

1. **Upload your resume** — Go to the Resume page, drag-and-drop your PDF/DOCX. AI extracts your profile.
2. **Search jobs** — On the Dashboard, click "Search Jobs" to discover opportunities from LinkedIn/Indeed/Google.
3. **Review matches** — Each job shows a match score (0–100). Click any job for details.
4. **AI match** — Click "Re-match" on any job to get AI-powered scoring with reasoning.
5. **Tailor resume** — On a job detail page, click "Tailor Resume" to generate a customized version.
6. **Cover letter** — Click "Cover Letter" to generate a short professional letter.
7. **Track progress** — Update application status (Saved → Applied → Interview → Offer → Rejected).

## Searching Jobs

Click **Configure** on the dashboard to customize your search before running it:

| Field | Description |
|-------|-------------|
| Search Terms | Job title/keywords (e.g. "backend engineer", "data scientist") |
| Location | City or leave empty for nationwide |
| Max Results | How many jobs to fetch (5–200) |
| Max Age | How old jobs can be, in hours |
| Job Sites | Toggle LinkedIn, Indeed, Google, Glassdoor on/off |
| Remote Only | Check to show only remote positions |

The background auto-search uses the default terms ("software engineer", "backend engineer", "full stack developer") — edit `backend/app/tasks.py` to customize those.

## Accessing the Database (DBeaver)

The SQLite database is stored at `backend/data/jobforge.db` on your host machine.

**Connect with DBeaver:**
1. Open DBeaver → New Database Connection
2. Select **SQLite**
3. Browse to `backend/data/jobforge.db` (in the JobForge project folder)
4. Click Finish

You can browse `jobs`, `user_profiles`, and `applications` tables directly.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ENV` | `development` | Environment mode |
| `DEBUG` | `true` | Enable debug logging |
| `DATABASE_URL` | `sqlite:///./jobforge.db` | Database connection |
| `AI_PROVIDER` | `google` | AI provider (`google` or `openai`) |
| `AI_MODEL` | `gemini-2.0-flash` | Model name |
| `GEMINI_API_KEY` | — | Google Gemini API key |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed CORS origins |
| `JOB_SEARCH_INTERVAL_HOURS` | `6` | Background search interval |
| `SECRET_KEY` | `change-me-in-production` | App secret key |

## License

MIT
