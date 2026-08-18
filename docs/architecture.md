# TraceVerity Architecture

TraceVerity is organized as a small monorepo with separate frontend, backend, worker, documentation, Docker, and script areas.

## Day 1 System Shape

```mermaid
flowchart TD
    User["User"] --> Frontend["Next.js Frontend"]
    Frontend --> API["FastAPI Backend"]
    API --> Postgres["PostgreSQL"]
    API --> Redis["Redis"]
    Redis --> Worker["Research Worker"]
    Worker --> Postgres
    Worker --> Planner["Planner Service"]
    Worker --> Search["Search Service"]
    Worker --> Fetch["Fetch and Parse"]
    Worker --> Evidence["Evidence Extractor"]
    Worker --> Writer["Report Writer"]
    Worker --> Verifier["Citation Verifier"]
```

## Planned Request Flow

1. The user creates a research run from the frontend.
2. The backend stores the run and enqueues background work.
3. The worker creates a structured research plan.
4. The worker searches web and academic sources.
5. The worker fetches and parses HTML and PDF sources.
6. Parsed documents are chunked and stored.
7. Evidence is extracted from source chunks.
8. Report sections are generated from evidence.
9. Citations are verified against their source chunks.
10. Progress is streamed to the frontend with Server-Sent Events.
11. The final report can be edited and exported to PDF.

## Core Services

- `frontend`: Next.js App Router UI with TypeScript and Tailwind CSS.
- `backend`: FastAPI API for projects, research runs, reports, sources, citations, and exports.
- `worker`: Background research pipeline runner.
- `postgres`: Primary relational database.
- `redis`: Queue and progress-event transport.

## Day 2 Backend Slice

The backend now has the first real API boundary:

- `POST /research-runs`
- `GET /research-runs/{research_run_id}`
- `GET /research-runs/{research_run_id}/events`
- `POST /research-runs/{research_run_id}/plan`
- `POST /research-runs/{research_run_id}/search`
- `POST /research-runs/{research_run_id}/report`
- `GET /research-runs/{research_run_id}/report`

The scaffold includes SQLAlchemy models for the full MVP table set, Pydantic request/response schemas, repository helpers, service layers, and Alembic configuration. Tables are auto-created at startup during the scaffold phase for local convenience; Alembic migrations are available for reproducible database setup.

## Week-One Pipeline

The week-one backend pipeline is intentionally sequential:

1. Create a research run.
2. Generate or fallback-create a research plan.
3. Generate search queries and metadata-only candidate sources.
4. Build a basic report from stored source metadata.
5. Attach metadata-only citations.

Week two replaces metadata-only report grounding with HTML/PDF parsing, chunking, evidence extraction, and real citation verification.

## Week-Two Evidence Pipeline

The backend now includes the first evidence pipeline:

1. Fetch stored source URLs with timeout and user-agent controls.
2. Parse HTML with Trafilatura and BeautifulSoup fallback.
3. Parse PDFs with PyMuPDF and keep page numbers.
4. Chunk extracted text into `source_chunks` with offsets where available.
5. Extract structured `evidence` records from chunks.
6. Rebuild reports with evidence-backed citations.

Citation verification remains a separate Day 13 service. Current Week 2 citation status means "grounded in stored evidence," not independently verified.

## Day 13-16 Product Slice

The Day 13 verifier now records `verification_results` for citations and marks citations as `verified`, `warning`, or `failed` based on stored evidence/source links.

The frontend now has the first real App Router workflow:

- `/` dashboard with recent research runs.
- `/research/new` new research form.
- `/runs/[id]` research run detail and report view.
- `/projects/[id]` project placeholder route.

FastAPI CORS allows local browser calls from the Next.js dev server.

## Day 17-20 Interaction Layer

The run detail page now consumes Server-Sent Events from `/research-runs/{id}/events` and renders a progress timeline. Report sections are editable through a patch endpoint, and the run detail view includes a source panel plus citation cards that show evidence text and verification status.

## Day 21-24 Readiness Layer

TraceVerity now has the first presentable MVP hardening layer:

- Workspace ownership is attached to `users` through `projects.owner_id`.
- Frontend requests send a simple dev auth identity with `X-TraceVerity-User-Email`.
- Research-run creation supports an `idempotency_key` so repeated job starts can return the same run.
- The run detail page has explicit loading, empty, failed, completed, cancellation, pipeline, and export states.
- `POST /research-runs/{id}/pipeline` runs the sequential MVP pipeline with retry boundaries.
- `POST /research-runs/{id}/exports/pdf` creates a downloadable PDF and stores metadata in `exports`.
- The worker package now has retryable pipeline job helpers that call the backend with user and idempotency headers.

## MVP Boundary

The first-month MVP should keep orchestration sequential and auditable. LangGraph, pgvector, multi-agent mode, browser automation, and team collaboration are future enhancements after the basic evidence pipeline is reliable.
