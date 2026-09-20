# TraceVerity

TraceVerity is an AI research platform for structured, evidence-grounded research. The MVP will accept a natural-language research request, create a research plan, search and parse sources, extract evidence, verify citations, generate an editable report, and export a polished PDF.

## Current Status

MVP release-candidate work is in place:

- Monorepo layout for frontend, backend, worker, docs, docker, scripts, and CI.
- FastAPI backend with owner-scoped research runs, planning, source ingestion, evidence extraction, citation verification, PDF export, and pipeline controls.
- Next.js research workspace with loading/empty/error states, live progress, editable report sections, source review, citation cards, and PDF export.
- Worker package with retryable, idempotency-aware pipeline job helpers.
- GitHub Actions CI for backend, frontend, worker, and Docker builds.
- Deployment-ready Dockerfiles plus Vercel and Render configuration starters.
- Docker Compose wiring for PostgreSQL, Redis, backend, worker, and frontend.
- Architecture, API, deployment, demo, launch, limitations, and technical-decision documentation.

## Repository Layout

```text
traceverity/
├── frontend/
├── backend/
├── worker/
├── docs/
├── docker/
├── scripts/
├── .github/workflows/
├── docker-compose.yml
├── .env.example
└── README.md
```

## Local Development

Copy the environment template:

```bash
cp .env.example .env
```

Start the local stack:

```bash
docker compose up --build
```

Services:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- Backend health check: `http://localhost:8000/health`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Day 2 API

Create a research run:

```bash
curl -X POST http://localhost:8000/research-runs \
  -H "Content-Type: application/json" \
  -H "X-TraceVerity-User-Email: demo@traceverity.local" \
  -d '{"topic":"How should AI research systems verify citations?","project_name":"TraceVerity Research"}'
```

Fetch a research run:

```bash
curl -H "X-TraceVerity-User-Email: demo@traceverity.local" \
  http://localhost:8000/research-runs/<research_run_id>
```

Stream starter progress events:

```bash
curl -N "http://localhost:8000/research-runs/<research_run_id>/events?user_email=demo@traceverity.local"
```

More endpoint details are in [docs/api.md](docs/api.md).

Run the full MVP release check:

```bash
./scripts/check_release.sh
```

Seed a demo run after the database is up:

```bash
docker compose exec backend python -m app.seed
```

Week 2 pipeline endpoints:

```bash
curl -X POST http://localhost:8000/research-runs/<research_run_id>/ingest
curl -X POST http://localhost:8000/research-runs/<research_run_id>/evidence
curl -X POST http://localhost:8000/research-runs/<research_run_id>/report
```

The report endpoint now prefers evidence-backed citations once parsed chunks and evidence exist.

Verify citations:

```bash
curl -X POST http://localhost:8000/research-runs/<research_run_id>/verify
```

Run the hardened sequential pipeline and export a PDF:

```bash
curl -X POST http://localhost:8000/research-runs/<research_run_id>/pipeline \
  -H "X-TraceVerity-User-Email: demo@traceverity.local"

curl -X POST http://localhost:8000/research-runs/<research_run_id>/exports/pdf \
  -H "X-TraceVerity-User-Email: demo@traceverity.local"
```

Frontend routes:

- Dashboard: `http://localhost:3000`
- New research: `http://localhost:3000/research/new`
- Run detail: `http://localhost:3000/runs/<research_run_id>`

The run detail view now includes:

- Server-Sent Events progress timeline
- Editable report sections
- Source panel
- Citation cards with evidence and verification status
- Pipeline, cancellation, and PDF export actions

## Roadmap

The one-month build plan is in [docs/TRACEVERITY_30_DAY_ROADMAP.md](docs/TRACEVERITY_30_DAY_ROADMAP.md).

## Architecture

The system design is documented in [docs/architecture.md](docs/architecture.md).

## Deployment And Demo

- Deployment guide: [docs/deployment.md](docs/deployment.md)
- Demo script: [docs/demo-script.md](docs/demo-script.md)
- Release checklist: [docs/release-checklist.md](docs/release-checklist.md)
- Technical decisions: [docs/technical-decisions.md](docs/technical-decisions.md)
- Known limitations: [docs/known-limitations.md](docs/known-limitations.md)
- Launch notes: [docs/launch-notes.md](docs/launch-notes.md)

## License

MIT

## Security

Never commit `.env` or production credentials. Store deployed secrets in the
hosting provider's secret manager and report vulnerabilities privately using
the process in [SECURITY.md](SECURITY.md).
