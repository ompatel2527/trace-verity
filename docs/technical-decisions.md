# Technical Decisions

## Monorepo

TraceVerity uses a small monorepo so the MVP can evolve quickly across frontend, backend, worker, docs, Docker, and scripts without multi-repo coordination overhead.

## FastAPI Backend

FastAPI gives the project typed request/response schemas, simple OpenAPI docs, and a clean path from local Docker Compose to hosted containers.

## SQLAlchemy and PostgreSQL

The database layer uses SQLAlchemy models with Alembic migrations. PostgreSQL is the production target, while tests use SQLite in memory to keep feedback fast.

## Sequential MVP Pipeline

The MVP pipeline is intentionally sequential and auditable: plan, search, ingest, extract evidence, write report, verify citations. This keeps failures easy to inspect before introducing distributed orchestration.

## Lightweight Month-One Auth

The current auth model scopes projects and research runs by `X-TraceVerity-User-Email`. This is acceptable for a controlled demo but should be replaced with Clerk, Auth.js, or another real auth provider before multi-user production use.

## Citation Verification Boundary

Citation verification checks whether a report citation links to stored source evidence and source chunks. It does not claim to prove broad factual truth. That boundary is deliberate for the first MVP.

## PDF Export

PDF export uses PyMuPDF because the project already depends on it for PDF parsing. This avoids adding another PDF stack during the first month.

## Worker Strategy

The worker package now has retryable job helpers and idempotency headers. A full Redis queue consumer can be layered on when the product needs true asynchronous scale.
