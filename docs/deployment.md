# Deployment Guide

TraceVerity is deployable as three services:

- Frontend: Next.js app in `frontend/`
- Backend: FastAPI app in `backend/`
- Worker: Python worker package in `worker/`

PostgreSQL and Redis are required in production.

## Recommended MVP Deployment

Use Vercel for the frontend and Render, Railway, or Fly.io for the backend, worker, PostgreSQL, and Redis. The repository includes:

- `frontend/vercel.json` for the frontend project.
- `render.yaml` as a Render blueprint starting point for backend, worker, Redis, and PostgreSQL.
- Production-shaped Dockerfiles for backend, frontend, and worker.

## Frontend Environment

Set these in Vercel:

```bash
NEXT_PUBLIC_API_BASE_URL=https://your-backend.example.com
NEXT_PUBLIC_TRACEVERITY_USER_EMAIL=demo@traceverity.local
NEXT_PUBLIC_TRACEVERITY_USER_NAME=TraceVerity Demo
```

For a public demo, keep the demo email. For a real private deployment, replace the month-one header auth with Clerk or Auth.js before onboarding other users.

## Backend Environment

Set these on the backend service:

```bash
APP_ENV=production
LOG_LEVEL=info
DATABASE_URL=postgresql+psycopg://...
REDIS_URL=redis://...
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-5
SEARCH_PROVIDER=local
MAX_SEARCH_RESULTS_PER_QUERY=3
FETCH_TIMEOUT_SECONDS=15
MAX_SOURCE_CHUNK_CHARS=1400
SOURCE_CHUNK_OVERLAP_CHARS=180
MAX_EVIDENCE_PER_CHUNK=2
CORS_ORIGINS=https://your-frontend.example.com
DEMO_USER_EMAIL=demo@traceverity.local
EXPORT_DIR=/app/exports
```

The backend normalizes `postgres://` and plain `postgresql://` URLs to SQLAlchemy's `postgresql+psycopg://` format.

## Worker Environment

Set these on the worker service:

```bash
APP_ENV=production
API_BASE_URL=https://your-backend.example.com
DATABASE_URL=postgresql+psycopg://...
REDIS_URL=redis://...
TRACEVERITY_WORKER_EMAIL=worker@traceverity.local
MAX_JOB_ATTEMPTS=3
JOB_RETRY_BACKOFF_SECONDS=1
JOB_POLL_SECONDS=30
```

## Production Verification

After deployment:

1. Open `GET /health` on the backend.
2. Open the frontend and create a research run.
3. Click `Run Pipeline`.
4. Confirm the report has sections, sources, citations, and verification statuses.
5. Click `Export PDF` and confirm the file downloads.
6. Check service logs for failed fetches or CORS errors.

## Release Check

Run the local release check before promoting a release:

```bash
./scripts/check_release.sh
```
