# TraceVerity API

The Day 2 backend exposes the first research-run endpoints. Routes are available under both `/api/v1` and the unversioned root paths for convenience during early development.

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
  "project_name": "TraceVerity Research"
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
  "topic": "How should AI research systems verify citations?",
  "status": "queued",
  "created_at": "2026-07-30T00:00:00Z",
  "updated_at": "2026-07-30T00:00:00Z",
  "started_at": null,
  "completed_at": null,
  "project": {
    "id": "project-id",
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

The Day 2 endpoint emits a starter `status` event and heartbeat. Day 3 and Day 4 work will connect this stream to actual planner, queue, and worker progress.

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
