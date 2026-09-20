# TraceVerity MVP Launch Notes

TraceVerity MVP is ready as a local and deployable research-agent prototype.

## What Works

- Create owner-scoped research workspaces.
- Start a research run from a natural-language topic.
- Generate a structured research plan.
- Generate candidate source metadata.
- Fetch and parse HTML/PDF sources.
- Store source chunks and extracted evidence.
- Generate editable report sections.
- Link citations to source records, chunks, and evidence.
- Verify citation linkage.
- Stream progress to the frontend.
- Inspect sources and citation cards.
- Export a PDF report.
- Run backend, frontend, worker, and Docker checks locally and in CI.

## What Comes Next

- Replace demo header auth with production auth.
- Add a real search provider.
- Move pipeline execution fully into Redis-backed background jobs.
- Store exports in persistent object storage.
- Add branded PDF templates and richer report editing.
- Deploy the public demo and record the walkthrough video.
