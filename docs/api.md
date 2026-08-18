# TraceVerity API

The backend exposes research-run endpoints under both `/api/v1` and the unversioned root paths for convenience during early development. Workspace routes use a simple month-one auth header:

```http
X-TraceVerity-User-Email: demo@traceverity.local
```

For browser `EventSource` and PDF downloads, pass the same identity as `?user_email=demo@traceverity.local`.

## Health

```http
GET /health
```

Example:

```bash
curl http://localhost:8000/health
```

## Create Research Run

```http
POST /research-runs
POST /api/v1/research-runs
```

Request body:

```json
{
  "topic": "How should AI research systems verify citations?",
  "project_name": "TraceVerity Research",
  "idempotency_key": "traceverity-research-ai-citation-verification"
}
```

Example:

```bash
curl -X POST http://localhost:8000/research-runs \
  -H "Content-Type: application/json" \
  -d '{"topic":"How should AI research systems verify citations?","project_name":"TraceVerity Research"}'
```

Response shape:

```json
{
  "id": "research-run-id",
  "project_id": "project-id",
  "idempotency_key": "traceverity-research-ai-citation-verification",
  "topic": "How should AI research systems verify citations?",
  "status": "queued",
  "created_at": "2026-07-30T00:00:00Z",
  "updated_at": "2026-07-30T00:00:00Z",
  "started_at": null,
  "completed_at": null,
  "project": {
    "id": "project-id",
    "owner_id": "user-id",
    "name": "TraceVerity Research",
    "created_at": "2026-07-30T00:00:00Z",
    "updated_at": "2026-07-30T00:00:00Z"
  }
}
```

## Get Research Run

```http
GET /research-runs/{research_run_id}
GET /api/v1/research-runs/{research_run_id}
```

Example:

```bash
curl http://localhost:8000/research-runs/<research_run_id>
```

## Stream Research Run Events

```http
GET /research-runs/{research_run_id}/events
GET /api/v1/research-runs/{research_run_id}/events
```

Example:

```bash
curl -N http://localhost:8000/research-runs/<research_run_id>/events
```

The event stream emits progress events for planner, search, fetch, parse, evidence, report, and verification states, followed by a status event.

## Create Research Plan

```http
POST /research-runs/{research_run_id}/plan
POST /api/v1/research-runs/{research_run_id}/plan
```

This uses the OpenAI Responses API when `OPENAI_API_KEY` is configured. Without an API key, TraceVerity creates a deterministic local fallback plan so development can continue offline.

## Search Candidate Sources

```http
POST /research-runs/{research_run_id}/search
POST /api/v1/research-runs/{research_run_id}/search
```

The Day 5 search service uses a provider interface and a local metadata-only provider. Real search-provider integration can be added behind the same interface.

## Build Basic Report

```http
POST /research-runs/{research_run_id}/report
POST /api/v1/research-runs/{research_run_id}/report
GET /research-runs/{research_run_id}/report
GET /api/v1/research-runs/{research_run_id}/report
```

The Day 6 report writer produces draft report sections and metadata-only citations from stored source records. Week 2 replaces these metadata citations with evidence-backed citations from parsed HTML and PDF chunks.

## Ingest And Parse Sources

```http
POST /research-runs/{research_run_id}/ingest
POST /api/v1/research-runs/{research_run_id}/ingest
```

The Day 8-10 ingestion service fetches stored source URLs, detects HTML/PDF content, parses text, and stores traceable `source_chunks`. HTML parsing uses Trafilatura with a BeautifulSoup fallback. PDF parsing uses PyMuPDF and preserves page numbers on chunks.

## Extract Evidence

```http
POST /research-runs/{research_run_id}/evidence
POST /api/v1/research-runs/{research_run_id}/evidence
```

The Day 11 extractor turns parsed chunks into structured evidence records with claim text, source chunk IDs, relevance scores, confidence values, and tags from the research plan.

## Evidence-Grounded Report V2

After evidence exists, `POST /research-runs/{research_run_id}/report` rebuilds report sections with evidence-backed citations. The report writer keeps the metadata-only fallback for early runs that have search results but no parsed evidence yet.

## Verify Citations

```http
POST /research-runs/{research_run_id}/verify
POST /api/v1/research-runs/{research_run_id}/verify
```

The Day 13 verifier checks that each citation points to stored source evidence and a source chunk. It records a `verification_result` for every citation and updates citation status to `verified`, `warning`, or `failed`.

## Live Progress Events

```http
GET /research-runs/{research_run_id}/events
```

The Day 17 event stream emits `progress` events for planning, searching, fetching, parsing, evidence extraction, report writing, and citation verification. Each event contains `step`, `status`, and `message`.

## Source Review Panel Data

```http
GET /research-runs/{research_run_id}/sources
GET /api/v1/research-runs/{research_run_id}/sources
```

Returns stored source metadata, parsed chunks, and extracted evidence for the run detail source panel.

## Edit Report Section

```http
PATCH /research-runs/{research_run_id}/report-sections/{section_id}
PATCH /api/v1/research-runs/{research_run_id}/report-sections/{section_id}
```

Request body:

```json
{
  "title": "Updated section title",
  "content": "Updated section content"
}
```

## Run Or Cancel Pipeline

```http
POST /research-runs/{research_run_id}/pipeline
POST /api/v1/research-runs/{research_run_id}/pipeline
POST /research-runs/{research_run_id}/cancel
POST /api/v1/research-runs/{research_run_id}/cancel
```

The Day 24 pipeline endpoint runs the sequential MVP pipeline with retry handling and idempotent service behavior. The cancel endpoint marks active queued/running work as `cancelled`.

## Export PDF

```http
POST /research-runs/{research_run_id}/exports/pdf
POST /api/v1/research-runs/{research_run_id}/exports/pdf
GET /research-runs/{research_run_id}/exports/{export_id}/download
GET /api/v1/research-runs/{research_run_id}/exports/{export_id}/download
```

PDF exports include the topic, research plan summary, report sections, citations, source list, and verification summary. Export metadata is stored in the `exports` table.
