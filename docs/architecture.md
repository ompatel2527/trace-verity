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

## MVP Boundary

The first-month MVP should keep orchestration sequential and auditable. LangGraph, pgvector, multi-agent mode, browser automation, and team collaboration are future enhancements after the basic evidence pipeline is reliable.

