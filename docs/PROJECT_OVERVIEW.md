# TraceVerity — Complete Project Overview

This document explains the whole project in one place: what TraceVerity is, how it
works end to end, what it is built with, and where its current limits are. It is
written against the code as it exists on the `main` branch (MVP release candidate).

---

## 1. What TraceVerity Is

TraceVerity is a research prototype that links report citations to stored evidence
when available. Some citations contain only source metadata. The default search
provider generates example URLs, so treat reports as demonstrations.

You type a research question (for example, *"How should AI research assistants
verify citations before publishing generated reports?"*). TraceVerity then:

1. Builds a structured research plan.
2. Generates candidate source URLs.
3. Attempts to download and parse those sources (HTML pages and PDFs).
4. Splits the text into chunks and extracts evidence sentences.
5. Writes a report with evidence or metadata citations.
6. Checks every citation's links and labels it `verified`, `warning`, or `failed`.
7. Lets you edit the report in the browser and export it as a PDF.

### The problem it addresses

AI research tools produce fluent text with citations that are often invented, point
at the wrong page, or don't contain the quoted claim. TraceVerity is built around
**traceability** rather than prose quality. Every citation is stored as a chain of
database records:

```
report section → citation → evidence → source chunk (with character offsets / page) → source (URL)
```

Readers can follow evidence links when present and flag citations that lack a passage.

---

## 2. Architecture At A Glance

```
┌────────────┐   HTTP + SSE   ┌──────────────────┐        ┌──────────────┐
│  Browser   │ ─────────────► │  FastAPI backend │ ─────► │ PostgreSQL 16│
│ (Next.js)  │ ◄───────────── │   (Python 3.12)  │        └──────────────┘
└────────────┘                │                  │ ─────► OpenAI API (planning)
                              │                  │ ─────► The web (fetch sources)
                              │                  │ ─────► Redis 7 (provisioned)
                              └──────────────────┘
                                       ▲
                                       │ HTTP (retrying job runner)
                              ┌──────────────────┐
                              │  Python worker   │
                              └──────────────────┘
```

```mermaid
flowchart TD
    User["User"] --> Frontend["Next.js Frontend"]
    Frontend -->|REST + SSE| API["FastAPI Backend"]
    API --> Postgres["PostgreSQL"]
    API --> OpenAI["OpenAI Responses API"]
    API --> Web["Source URLs (httpx)"]
    API -.-> Redis["Redis (queue, planned)"]
    Worker["Worker"] -->|POST /pipeline| API
```

Five services run together under Docker Compose:

| Service    | Port | Role |
|------------|------|------|
| `frontend` | 3000 | Next.js UI: dashboard, new research form, run detail/report workspace |
| `backend`  | 8000 | FastAPI API: owns all data and runs the research pipeline |
| `worker`   | —    | Python job runner that triggers the pipeline with retries and idempotency |
| `postgres` | 5432 | Primary database |
| `redis`    | 6379 | Provisioned for the future job queue and progress events |

---

## 3. Technology Stack

### Frontend

| Technology | Version | What it does here |
|------------|---------|-------------------|
| **Next.js** (App Router) | 15 | Routing by folder: `app/page.tsx` (dashboard), `app/research/new/` (form), `app/runs/[id]/` (run detail), `app/projects/[id]/` (placeholder) |
| **React** | 19 | UI components: progress timeline, editable report sections, source panel, citation cards |
| **TypeScript** | 5.8 | `app/lib/types.ts` mirrors the backend response shapes |
| **Plain CSS + CSS variables** | — | `app/globals.css` design tokens (`--background`, `--foreground`, `--muted`, …). Tailwind v4 is listed as a dev dependency but is not wired in. |
| **EventSource** (browser API) | — | Consumes the backend's Server-Sent Events progress stream |
| **Node test runner** | 22 | `node --test tests/*.test.mjs` smoke tests |

`app/lib/api.ts` is the single API client; it sends the `X-TraceVerity-User-Email`
header on every request.

### Backend

| Technology | What it does here |
|------------|-------------------|
| **Python 3.12** | Runtime |
| **FastAPI** | HTTP framework: typed routes, auto OpenAPI docs at `/docs`, dependency injection (e.g. `require_current_user`) |
| **Uvicorn** | ASGI server (supports async streaming for SSE) |
| **Pydantic** | Request/response validation (`app/schemas/`) |
| **pydantic-settings** | Typed config loaded from `.env` (`app/config.py`) |
| **SQLAlchemy 2.0** | ORM — Python classes in `app/models/` map to tables; modern `select()` query style |
| **psycopg 3** | PostgreSQL driver |
| **Alembic** | Versioned database migrations (`backend/alembic/versions/`) |
| **OpenAI SDK** (Responses API) | Generates the research plan using structured outputs with a strict JSON schema |
| **httpx** | Fetches source URLs with timeout and a custom user agent |
| **Trafilatura** | Extracts main article text from HTML (strips nav, ads, footers) |
| **BeautifulSoup 4** | Fallback HTML text extraction and page-title extraction |
| **PyMuPDF** (`fitz`) | Extracts PDF text page by page **and** generates the PDF export |
| **pytest** / **Ruff** | Tests and linting |

### Data and infrastructure

| Technology | What it does here |
|------------|-------------------|
| **PostgreSQL 16** | Main relational store (12 tables) |
| **SQLite (in-memory)** | Used only by backend tests for speed |
| **Redis 7** | Provisioned in Compose and config; not yet read from or written to |
| **Docker / Docker Compose** | One `Dockerfile` per service; `docker-compose.yml` runs the full stack with live code mounts |
| **GitHub Actions** | `.github/workflows/ci.yml` — backend tests, frontend build/tests, worker tests, Docker builds |
| **Render** | `render.yaml` — backend + worker as Docker services, managed Postgres + Redis |
| **Vercel** | `frontend/vercel.json` — frontend hosting |

---

## 4. Repository Layout

```text
TraceVerity/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, startup, /health
│   │   ├── config.py            # Settings from .env
│   │   ├── seed.py              # Demo data seeder
│   │   ├── api/
│   │   │   ├── deps.py          # DB session + current-user dependencies
│   │   │   └── v1/research_runs.py   # All research-run routes
│   │   ├── db/                  # Engine, session, Base, create_all
│   │   ├── models/              # SQLAlchemy tables (one file per table)
│   │   ├── schemas/             # Pydantic request/response models
│   │   ├── repositories/        # Query helpers (owner-scoped lookups)
│   │   └── services/            # Business logic — the pipeline lives here
│   ├── alembic/                 # Migrations
│   └── tests/                   # pytest suites (week1, week2, week4, runs)
├── frontend/
│   ├── app/                     # Next.js App Router pages + lib/
│   └── tests/                   # Node smoke test
├── worker/
│   ├── traceverity_worker/      # Retrying pipeline job client
│   └── tests/
├── docs/                        # Architecture, API, deployment, demo, decisions, limits
├── scripts/                     # check_release.sh, seed_dev.py
├── docker/                      # Docker notes
├── docker-compose.yml
├── render.yaml
└── .env.example
```

### Backend layering

```
api/v1/        → routes: parse the request, call a service, return a schema
services/      → business logic (planner, search, ingestion, evidence, report, verifier, pipeline, export)
repositories/  → reusable database queries
models/        → SQLAlchemy tables
schemas/       → Pydantic shapes for the API
```

Routes stay thin; services can be tested without going through HTTP.

---

## 5. Data Model

Twelve tables. The core chain is what makes citations traceable.

```
users
  └── projects                (owner_id → users)
        └── research_runs     (status, idempotency_key, timestamps)
              ├── research_plans        (objective, key_questions, search_strategy, report_outline, evaluation_criteria)
              ├── search_queries        (query text, results_count, status)
              ├── sources               (url, canonical_url, title, publisher, snippet, parse_status, content_type)
              │     └── source_chunks   (chunk_index, text, page_number, char_start, char_end)
              ├── evidence              (source_chunk_id, claim, evidence_text, relevance_score, confidence, tags)
              ├── report_sections       (section_index, title, content, status: draft/edited)
              ├── citations             (report_section_id, source_id, source_chunk_id, evidence_id, claim_text, citation_text, status)
              │     └── verification_results   (status, reason)
              └── exports               (export_type, status, file_path)
```

### Research run status lifecycle

```
queued → running → planned → searched → parsed → evidence_extracted → reported → verified
                                                                    ↘ failed
                                                                    ↘ cancelled
```

A failure or cancellation can interrupt the sequence at multiple stages. A run marked
`verified` has finished checking citations. Individual citations can still fail.

### Citation status lifecycle

- Created by the report writer as `metadata_only` (only source metadata available) or
  `evidence_backed` (linked to an evidence record and chunk).
- Overwritten by the verifier with `verified`, `warning`, or `failed`, plus a reason
  stored in `verification_results`.

---

## 6. How The Pipeline Works (Step By Step)

The orchestrator is `backend/app/services/pipeline.py` (`ResearchPipelineService`).
Calling `POST /research-runs/{id}/pipeline` runs all six steps in order. Each step is
also exposed as its own endpoint so it can be run and inspected individually.

### Step 1 — Plan (`services/planner.py`)

- If `OPENAI_API_KEY` is set, calls the **OpenAI Responses API** with a developer
  instruction and the topic, requesting output in a **strict JSON schema**:
  `objective`, `key_questions` (≥3), `search_strategy` (≥3), `report_outline` (≥4),
  `evaluation_criteria` (≥3).
- The response is validated with Pydantic (`ResearchPlanDraft`).
- If there is no key, or the response fails to parse/validate, it falls back to a
  **deterministic template plan** built from the topic (6-section outline: Executive
  Summary, Background and Context, Key Findings, Evidence Review, Risks and
  Limitations, Conclusion).
- Stores a `research_plans` row; status → `planned`.

### Step 2 — Search (`services/search.py`)

- Turns each `search_strategy` entry into a `search_queries` row (deduplicated).
- Sends each query to a **`SearchProvider`** (a Python `Protocol` interface, so
  providers are swappable).
- The default `LocalSearchProvider` returns three template results per query
  (an example.com page, a Google Scholar search URL, a Google web search URL). It is
  a placeholder until a real search API is connected.
- Every URL is **canonicalized** (lowercased host, `utm_*` params stripped, trailing
  slash removed) and deduplicated per run before a `sources` row is stored with
  `parse_status = metadata_only`.
- Status → `searched`.

### Step 3 — Ingest (`services/ingestion.py`, `fetcher.py`, `parsing.py`, `chunker.py`)

For each source:

1. **Fetch** with httpx (`FETCH_TIMEOUT_SECONDS`, user agent `TraceVerityBot/0.1`),
   following redirects.
2. **Parse**:
   - **PDF** (content type or `.pdf` URL) → PyMuPDF extracts text page by page, so
     each chunk keeps its **page number**.
   - **HTML** → Trafilatura extracts the main content; if it returns nothing,
     BeautifulSoup strips `script`/`style`/`noscript` and takes the remaining text.
     The `<title>` replaces placeholder source titles.
3. **Chunk** (`chunk_text`): whitespace is normalized, then text is cut into windows
   of up to `MAX_SOURCE_CHUNK_CHARS` (1400) with `SOURCE_CHUNK_OVERLAP_CHARS` (180)
   of overlap. Cuts prefer a sentence boundary (`. ` or newline) in the second half of
   the window. Each chunk stores `char_start` / `char_end` offsets.
4. Store `source_chunks`; mark the source `parsed`, `empty`, or `failed` (fetch/parse
   errors are recorded on the source instead of crashing the run).

Status → `parsed`.

### Step 4 — Extract evidence (`services/evidence_extractor.py`)

- Splits each chunk into sentences (regex on `.`, `!`, `?`).
- Keeps sentences of at least 60 characters, up to `MAX_EVIDENCE_PER_CHUNK` (2) per chunk.
- Scores relevance with a heuristic: base 0.45, plus up to 0.4 for length, plus 0.15
  if the sentence contains a number (specificity), capped at 0.95.
- Confidence is a fixed 0.65; tags are the plan's first three key questions.
- Stores `evidence` rows linked to their chunk. Status → `evidence_extracted`.
- Skips work if evidence already exists for the run (idempotent).

### Step 5 — Write the report (`services/report_writer.py`)

- One `report_sections` row per heading in the plan's `report_outline`.
- Evidence is split into roughly equal buckets and assigned to sections in order.
- Section content is assembled from a template plus numbered evidence claims
  (`[1] …`, `[2] …`). If no evidence exists, it falls back to source metadata and
  clearly says it is a first-pass placeholder.
- Creates up to four **evidence-backed citations** per section (linked to
  `source_id`, `source_chunk_id`, `evidence_id`), or metadata-only citations for the
  first three sections when no evidence exists.
- If a report already exists with only metadata citations and evidence is now
  available, it rebuilds the report with evidence-backed citations.
- Status → `reported`.

### Step 6 — Verify citations (`services/citation_verifier.py`)

For each citation, records a status and a human-readable reason:

| Condition | Result |
|-----------|--------|
| Has evidence but no chunk, or no source | `failed` |
| Evidence's chunk ≠ citation's chunk | `failed` |
| Evidence text is empty | `failed` |
| Citation text differs from stored evidence text | `warning` |
| All links consistent and text matches | `verified` |
| No evidence, but has source + citation text | `warning` |
| No source and no evidence | `failed` |

Status → `verified`.

**Important boundary:** this checks for source and chunk links and compares
citation text with stored evidence. It does not recheck the original passage. It does **not** judge whether the evidence
semantically supports the claim, or whether the claim is true. That is a deliberate
MVP boundary (see `docs/technical-decisions.md`).

### Reliability built into the orchestrator

- **Retries:** every step runs inside `_with_retry` — up to 3 attempts with linear
  backoff. `ValueError` (bad input, e.g. "no plan yet") is raised immediately rather
  than retried.
- **Cancellation:** between steps, the run is re-read from the database; if its status
  is `cancelled` (via `POST /research-runs/{id}/cancel`), the pipeline stops cleanly.
- **Failure handling:** any unrecovered error marks the run `failed` with a
  `completed_at` timestamp.
- **Re-run safety:** runs already `verified` or `cancelled` are returned unchanged.

---

## 7. API Reference

Run routes accept both `/research-runs` and `/api/v1/research-runs` and use the
supplied demo identity. The separate `/health` endpoint requires no identity.

| Method | Path | Purpose |
|--------|------|---------|
| `GET`  | `/health` | Liveness check |
| `GET`  | `/research-runs` | List the user's recent runs |
| `POST` | `/research-runs` | Create a run (`topic`, `project_name` or `project_id`, optional `idempotency_key`) |
| `GET`  | `/research-runs/{id}` | Get one run |
| `POST` | `/research-runs/{id}/plan` | Step 1 only |
| `POST` | `/research-runs/{id}/search` | Step 2 only |
| `POST` | `/research-runs/{id}/ingest` | Step 3 only |
| `POST` | `/research-runs/{id}/evidence` | Step 4 only |
| `GET`  | `/research-runs/{id}/sources` | Sources with chunks for review |
| `POST` | `/research-runs/{id}/report` | Step 5 only |
| `GET`  | `/research-runs/{id}/report` | Report sections + citations |
| `PATCH`| `/research-runs/{id}/report-sections/{section_id}` | Edit a section (status → `edited`) |
| `POST` | `/research-runs/{id}/verify` | Step 6 only |
| `POST` | `/research-runs/{id}/pipeline` | Run all six steps |
| `POST` | `/research-runs/{id}/cancel` | Cancel a run |
| `POST` | `/research-runs/{id}/exports/pdf` | Generate a PDF export |
| `GET`  | `/research-runs/{id}/exports/{export_id}/download` | Download the PDF |
| `GET`  | `/research-runs/{id}/events` | Server-Sent Events progress stream |

More detail and example requests: [`docs/api.md`](api.md).

---

## 8. Supporting Features

### Authentication and ownership (`api/deps.py`)

- The current user is identified by the `X-TraceVerity-User-Email` header (or a
  `user_email` query parameter for SSE, since `EventSource` can't set headers),
  falling back to `DEMO_USER_EMAIL`.
- Users are created on first sight (`get_or_create_by_email`).
- Projects carry an `owner_id`; every run lookup joins through the project and filters
  by owner. Anyone who supplies another user's identity can impersonate them.
- This is a **development/demo auth model** — the header is trusted as-is.

### Idempotency (`services/research_runs.py`)

Creating a run with an `idempotency_key` returns the existing run for that project and
key instead of creating a duplicate. The worker also sends an `Idempotency-Key` header
on pipeline calls.

### Live progress (`services/progress.py` + `/events`)

- The progress timeline is **derived from database state**: planning is complete if a
  plan exists, searching if queries exist, parsing if chunks exist, and so on. The
  first incomplete step is `active`; later ones are `pending`.
- The `/events` endpoint streams the timeline as SSE `progress` events, then a
  `status` event and a `heartbeat`, and closes. The browser's `EventSource`
  auto-reconnects, so the UI refreshes periodically.

### Report editing

`PATCH /research-runs/{id}/report-sections/{section_id}` updates a section's title/content and marks it `edited`.
The run detail page renders sections as editable fields.

### PDF export (`services/exports.py`)

Builds (or reuses) the report, then uses PyMuPDF to write a PDF containing the
sections, citations, sources, and verification results to
`EXPORT_DIR/<run_id>/<export_id>.pdf`. An `exports` row records the file path and
status; the download endpoint serves it.

### Worker (`worker/traceverity_worker/jobs.py`)

- `ResearchPipelineJob` = run ID + idempotency key + worker identity.
- `PipelineClient` POSTs to the backend's `/pipeline` or `/cancel` endpoints using
  only the standard library (`urllib`).
- `run_with_retries` retries up to `MAX_JOB_ATTEMPTS` with backoff.
- A Redis queue consumer is not implemented yet — the default flow is the frontend
  calling `/pipeline` directly.

### Frontend pages

| Route | What it shows |
|-------|---------------|
| `/` | Dashboard: totals (total / active / verified) and recent runs |
| `/research/new` | Form: project name + research topic |
| `/runs/[id]` | Progress timeline (SSE), Run Pipeline / Cancel / Export PDF buttons, editable report sections, source panel, citation cards with evidence and verification status; explicit loading / empty / failed / completed states |
| `/projects/[id]` | Placeholder |

---

## 9. Configuration

Backend settings come from environment variables or `.env` via `app/config.py`.
The frontend reads `NEXT_PUBLIC_*` variables separately. See `.env.example`.

| Variable | Default | Meaning |
|----------|---------|---------|
| `DATABASE_URL` | Compose Postgres | `postgres://` and `postgresql://` are normalized to `postgresql+psycopg://` |
| `REDIS_URL` | Compose Redis | Reserved for the queue |
| `OPENAI_API_KEY` | empty | Empty → template planner is used |
| `OPENAI_MODEL` | `gpt-5` | Planner model |
| `SEARCH_PROVIDER` | `local` | Only `local` is implemented |
| `MAX_SEARCH_RESULTS_PER_QUERY` | 3 | Results stored per query |
| `FETCH_TIMEOUT_SECONDS` | 15 | Per-source fetch timeout |
| `MAX_SOURCE_CHUNK_CHARS` | 1400 | Chunk window size |
| `SOURCE_CHUNK_OVERLAP_CHARS` | 180 | Overlap between chunks |
| `MAX_EVIDENCE_PER_CHUNK` | 2 | Evidence sentences per chunk |
| `CORS_ORIGINS` | `http://localhost:3000,…` | Allowed browser origins |
| `EXPORT_DIR` | `exports` | Where PDFs are written |
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000` | Frontend → backend URL |
| `NEXT_PUBLIC_TRACEVERITY_USER_EMAIL` | `demo@traceverity.local` | Identity the frontend sends |

`.env` is git-ignored; never commit it.

---

## 10. Running It Locally

Prerequisite: **Docker Desktop must be running**.

```bash
cp -n .env.example .env          # only if .env doesn't exist yet
docker compose up --build
```

Then open `http://localhost:3000`. Health check: `http://localhost:8000/health`.

**Database setup:** the backend calls `Base.metadata.create_all()` on startup, so a
fresh database gets its tables automatically. For an existing database, back it up and
compare its schema with the Alembic revisions before applying migrations.
Check the recorded revision with `docker compose exec backend alembic current`.
Stamping a revision changes the recorded version without applying schema changes.

**Port 3000 already in use?** Another dev server (e.g. a different Next.js app) is
holding it — stop that server, or remap the frontend port.

Seed a demo run: `docker compose exec backend python -m app.seed`.

Full release check (backend, frontend, worker, Docker): `./scripts/check_release.sh`.

Demo walkthrough: [`docs/demo-script.md`](demo-script.md).

---

## 11. Testing and CI

- **Backend** (`backend/tests/`, pytest, in-memory SQLite): run creation and
  ownership, week-1 pipeline (plan/search/report), week-2 pipeline
  (parsing/chunking/evidence), week-4 readiness (idempotency, pipeline, cancel, export).
- **Worker** (`worker/tests/test_jobs.py`): retry and job behavior.
- **Frontend** (`frontend/tests/smoke.test.mjs`): smoke test plus `next build`.
- **CI** (`.github/workflows/ci.yml`): runs all of the above plus Docker image builds
  on pull requests and pushes to `main`.

---

## 12. Deployment

- **Backend + worker → Render** (`render.yaml`): Docker services, managed Postgres and
  Redis wired via `fromDatabase` / `fromService`, health check on `/health`,
  `OPENAI_API_KEY` and `CORS_ORIGINS` set as secrets.
- **Frontend → Vercel** (`frontend/vercel.json`): standard Next.js build.
- Details: [`docs/deployment.md`](deployment.md).

---

## 13. Key Design Decisions

| Decision | Why |
|----------|-----|
| **Monorepo** | One place for frontend, backend, worker, docs, and CI while the MVP moves fast |
| **Sequential, step-per-table pipeline** | Every step's output is persisted, so failures are easy to inspect, steps can be re-run individually, and each is testable in isolation. Distributed orchestration (LangGraph, multi-agent) is deferred until the steps are reliable. |
| **Structured outputs + template fallback for planning** | A template plan lets the pipeline continue if the model call fails |
| **Overlapping, offset-tracked chunks** | Overlap reduces the risk of splitting a passage across chunks; citations can point at an exact location (and page for PDFs) |
| **Pluggable `SearchProvider`** | Swap the stub for a real search API without touching the pipeline |
| **PostgreSQL with foreign keys** | The product's promise is unbroken links from claim to source; relational constraints enforce that. pgvector can be added later for semantic retrieval. |
| **PyMuPDF for parsing and export** | One dependency for both PDF jobs |
| **SSE over WebSockets** | Progress flows one way; SSE is plain HTTP with built-in reconnect |
| **Header-based auth for now** | Enough to demo per-user ownership; replace with Clerk/Auth.js before real users |

---

## 14. Current Limitations (Honest State)

| Area | Current state | Planned upgrade |
|------|---------------|-----------------|
| Search | `LocalSearchProvider` returns template URLs, not live results | Real provider (e.g. Tavily, Brave, Serper, Semantic Scholar) behind the existing interface |
| Evidence extraction | Sentence-split heuristic; fixed confidence | Embedding retrieval (pgvector) against key questions, or LLM claim extraction with quoted spans |
| Report writing | Template text + evidence claims, not LLM-written prose | LLM synthesis constrained to cited evidence |
| Verification | Checks linkage integrity; evidence-backed citations copy the evidence text, so they pass by construction | Entailment check (NLI model or LLM judge) that evidence supports the claim; verify quoted span exists at stored offsets |
| Execution | Pipeline runs synchronously inside the HTTP request | Enqueue in Redis (RQ/Celery/Arq), return `202`, worker executes steps |
| Live progress | SSE sends a snapshot and closes; relies on auto-reconnect | Worker publishes events to Redis pub/sub; SSE endpoint relays them continuously |
| Auth | Trusted email header | Real auth provider + JWT verification |
| Idempotency | Check-then-insert can race under concurrency | Unique constraint on `(project_id, idempotency_key)` |
| Schema management | Startup `create_all` alongside Alembic can drift | Run migrations on deploy; drop `create_all` |
| Exports | Stored on the container filesystem | Object storage (S3/R2) |
| Scope | English HTML/PDF, single-user workflow, no billing/orgs/audit log | Team collaboration, more formats |

Also see [`docs/known-limitations.md`](known-limitations.md).

---

## 15. Glossary

- **Research run** — one end-to-end execution for a single topic.
- **Source** — a URL found during search, with metadata and parse status.
- **Source chunk** — a ~1400-character slice of a source's text with offsets/page.
- **Evidence** — a sentence extracted from a chunk, with a claim, relevance score, and tags.
- **Citation** — a link from a report section to evidence/chunk/source.
- **Verification result** — the verifier's status and reason for a citation.
- **SSE (Server-Sent Events)** — one-way HTTP streaming from server to browser.
- **Idempotency key** — a client-chosen key that makes a repeated create request return the same run.
- **Structured outputs** — an LLM mode that forces the response to match a JSON schema.

---

## 16. Related Docs

- [`architecture.md`](architecture.md) — system design and build history
- [`api.md`](api.md) — endpoint examples
- [`technical-decisions.md`](technical-decisions.md)
- [`known-limitations.md`](known-limitations.md)
- [`deployment.md`](deployment.md)
- [`demo-script.md`](demo-script.md)
- [`release-checklist.md`](release-checklist.md)
- [`launch-notes.md`](launch-notes.md)
- [`TRACEVERITY_30_DAY_ROADMAP.md`](TRACEVERITY_30_DAY_ROADMAP.md)
