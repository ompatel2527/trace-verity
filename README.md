# TraceVerity

TraceVerity is an AI research platform for structured, evidence-grounded research. The MVP will accept a natural-language research request, create a research plan, search and parse sources, extract evidence, verify citations, generate an editable report, and export a polished PDF.

## Current Status

Day 21-24 work is in place:

- Monorepo layout for frontend, backend, worker, docs, docker, scripts, and CI.
- FastAPI backend with owner-scoped research runs, planning, source ingestion, evidence extraction, citation verification, PDF export, and pipeline controls.
- Next.js research workspace with loading/empty/error states, live progress, editable report sections, source review, citation cards, and PDF export.
- Worker package with retryable, idempotency-aware pipeline job helpers.
- Docker Compose wiring for PostgreSQL, Redis, backend, worker, and frontend.
- Architecture, API, and one-month roadmap documentation.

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

Run the week-one backend checks:

```bash
docker compose build backend
docker compose run --rm --no-deps backend ruff check app tests
docker compose run --rm --no-deps backend pytest -q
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

The initial system design is documented in [docs/architecture.md](docs/architecture.md).

## License

MIT
