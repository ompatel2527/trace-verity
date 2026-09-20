# TraceVerity 30-Day Build Roadmap

## Project Goal

Build TraceVerity as a production-quality AI research platform that accepts a natural-language research request, plans the research, searches web and academic sources, extracts evidence, verifies citations, generates an editable report, streams progress in a web UI, and exports a polished PDF.

## MVP Rule

For the first month, keep the system sequential and reliable. Do not introduce LangGraph, pgvector semantic retrieval, multi-agent behavior, browser automation, or team collaboration until the basic pipeline works end to end.

The MVP is done when a user can:

- Enter a research topic.
- See a structured research plan.
- Watch live research progress.
- Receive a cited report.
- Inspect sources and citation evidence.
- Edit the report.
- Export a PDF.
- Run the project locally with Docker Compose.

## Month Structure

### Week 1: Backend Foundation and First End-to-End Research Run

Goal: Build the backend skeleton and prove that a topic can become a basic cited report.

#### Day 1: Repository and Architecture Setup

- Create the monorepo structure:
  - `frontend/`
  - `backend/`
  - `worker/`
  - `docs/`
  - `docker/`
  - `scripts/`
  - `.github/workflows/`
- Add root `README.md`, `.env.example`, `.gitignore`, and MIT license.
- Add Docker Compose services for PostgreSQL, Redis, backend, worker, and frontend.
- Write the first architecture diagram in `docs/architecture.md`.

Deliverable: Project boots with placeholder frontend, backend health check, PostgreSQL, and Redis.

#### Day 2: FastAPI Backend Skeleton

- Set up FastAPI with Python 3.12.
- Add Pydantic settings and environment loading.
- Add SQLAlchemy and Alembic.
- Add base API routes:
  - `GET /health`
  - `POST /research-runs`
  - `GET /research-runs/{id}`
  - `GET /research-runs/{id}/events`
- Add project and research run models.

Deliverable: API can create and fetch a research run.

#### Day 3: Database Schema v1

- Status: Complete in code.
- Implemented the first models and migrations for:
  - `users`
  - `projects`
  - `research_runs`
  - `research_plans`
  - `search_queries`
  - `sources`
  - `source_chunks`
  - `evidence`
  - `report_sections`
  - `citations`
  - `verification_results`
  - `exports`
- Added repository/service layers for common CRUD operations.
- Added seed script for local development.

Deliverable: Database schema supports the full MVP workflow.

#### Day 4: Planner Service

- Status: Complete in code.
- Integrated the OpenAI Responses API behind the planner service, with a local fallback when no API key is configured.
- Built a planner service that turns a user topic into:
  - Research objective
  - Key questions
  - Search strategy
  - Expected report outline
  - Evaluation criteria
- Store the plan in `research_plans`.
- Add tests for planner output shape.

Deliverable: A research topic becomes a structured plan.

#### Day 5: Search Service

- Status: Complete in code.
- Built a search abstraction with a provider interface.
- Started with a local metadata-only search provider.
- Generate search queries from the research plan.
- Store search queries and source metadata.
- Deduplicate sources by canonical URL.

Deliverable: A research plan produces stored candidate sources.

#### Day 6: Basic Report Writer

- Status: Complete in code.
- Generate a simple section-by-section report from stored source metadata.
- Store `report_sections` and initial metadata-only `citations`.
- Return the report through the API.

Deliverable: First end-to-end flow from topic to rough cited report.

#### Day 7: Week 1 Stabilization

- Status: Complete in code.
- Added unit tests for database, planner, search, report writing, and URL canonicalization.
- Improved API error handling for missing projects and missing plans.
- Updated README and API/architecture documentation.
- Recorded the metadata-only limitation for Week 1.

Deliverable: Backend MVP skeleton is stable and documented.

### Week 2: Parsing, Evidence, and Citation Verification

Goal: Make the research output evidence-grounded instead of just summarized.

#### Day 8: HTML Fetching and Parsing

- Status: Complete in code.
- Added URL fetcher with timeout, user agent, redirects, and content-type handling.
- Added HTML parser with Trafilatura and BeautifulSoup fallback.
- Added source parse statuses for parsed, empty, and failed outcomes.

Deliverable: Web sources are downloaded and parsed into usable text.

#### Day 9: PDF Fetching and Parsing

- Status: Complete in code.
- Added PDF detection by content type and URL suffix.
- Added PyMuPDF parsing.
- Store page-numbered chunks.
- Capture PDF metadata title when available.

Deliverable: PDF sources are parsed into traceable chunks.

#### Day 10: Chunking System

- Status: Complete in code.
- Built a chunking module for HTML and PDF text.
- Store chunks with:
  - Source ID
  - Chunk index
  - Page number when available
  - Text
  - Character offsets when available
- Added tests for HTML chunks, PDF page numbers, and ingestion persistence.

Deliverable: Every source becomes traceable source chunks.

#### Day 11: Evidence Extraction

- Status: Complete in code.
- Built an evidence extractor that produces structured evidence records:
  - Claim
  - Supporting quote or paraphrased evidence
  - Source chunk ID
  - Relevance score
  - Confidence
  - Tags or key question mapping
- Store evidence in the database.
- Added tests for chunk-grounded evidence extraction.

Deliverable: The system extracts evidence, not just summaries.

#### Day 12: Report Writer v2

- Status: Complete in code.
- Rewrote report generation to prefer evidence records when available.
- Generate sections from the planned outline.
- Attach citations to specific evidence records and source chunks.
- Keep metadata-only report fallback when no parsed evidence exists.

Deliverable: Report generation is grounded in stored evidence.

#### Day 13: Citation Verifier

- Status: Complete in code.
- Built citation verification as an independent service.
- For each citation, verify:
  - The cited source exists.
  - The cited chunk supports the claim.
  - The source URL or PDF page is traceable.
  - The citation is not hallucinated.
- Store pass/fail/warning results in `verification_results`.

Deliverable: Every citation receives a verification status.

#### Day 14: Week 2 Stabilization

- Status: Complete in code.
- Added tests for fetch, parse, evidence, report, and verification.
- Added test fixtures generated in code for HTML and PDF documents.
- Added backend API docs.
- Updated architecture docs with the evidence pipeline.

Deliverable: Evidence-backed research pipeline works from topic to verified report.

### Week 3: Frontend, Live Progress, Editor, and Source Review

Goal: Turn the backend pipeline into a usable research product.

#### Day 15: Next.js App Setup

- Status: Complete in code.
- Continued the Next.js App Router setup with TypeScript and project CSS.
- Created core routes:
  - Dashboard
  - Project page
  - New research page
  - Research run page
- Added API client and shared types.

Deliverable: Frontend shell can connect to the backend.

#### Day 16: Dashboard and New Research Flow

- Status: Complete in code.
- Built the project sidebar.
- Built the new research form.
- Added create-run flow.
- Navigate users to the research run page after submission.

Deliverable: User can start a research run from the UI.

#### Day 17: Server-Sent Events Progress Timeline

- Status: Complete in code.
- Implemented backend progress events derived from stored run data.
- Stream events from backend to the frontend.
- Added live timeline states:
  - Planning
  - Searching
  - Fetching
  - Parsing
  - Extracting evidence
  - Writing report
  - Verifying citations
  - Complete
  - Failed

Deliverable: User sees live research progress.

#### Day 18: Report Viewer and TipTap Editor

- Status: Complete in code with a native section editor.
- Render generated report sections as editable content.
- Save edits back to the backend.
- Preserve citation badges alongside each editable section.
- TipTap is deferred until richer document editing is needed.

Deliverable: User can edit the generated report.

#### Day 19: Sources Panel

- Status: Complete in code.
- Built a source viewer panel.
- Show source metadata and extracted evidence context.
- Citation cards expose linked evidence text.

Deliverable: User can inspect where claims came from.

#### Day 20: Citation Hover Cards

- Status: Complete in code.
- Added citation badges in the report editor.
- Added citation cards with:
  - Source title
  - URL or PDF page
  - Supporting evidence
  - Verification status
- Visually distinguish citation and verification status in the side panel.

Deliverable: Citations are clickable, inspectable, and trust-oriented.

#### Day 21: Week 3 Stabilization

- Status: Complete in code.
- Added frontend loading and empty states on the dashboard and run detail workspace.
- Added failed/cancelled/completed status styling.
- Polished the responsive run detail button cluster and empty report state.
- Added backend readiness tests for the new week-four surfaces.

Deliverable: TraceVerity feels like a coherent research application.

### Week 4: Auth, Export, Testing, Deployment, and Demo

Goal: Make the MVP presentable, deployable, tested, and documented.

#### Day 22: Authentication

- Status: Complete in code.
- Added pragmatic month-one workspace auth using `X-TraceVerity-User-Email`.
- Added demo user fallback for local development.
- Connected users to projects through `projects.owner_id`.
- Scoped research-run list/get/create and all run subroutes to the current user.

Deliverable: Users have private research workspaces.

#### Day 23: PDF Export

- Status: Complete in code.
- Added PDF export endpoint and download endpoint.
- Converts report content into a structured PDF.
- Includes:
  - Title
  - Research plan summary
  - Report sections
  - Citations
  - Source list
  - Verification summary
- Stores export metadata in `exports`.
- Added frontend Export PDF action.

Deliverable: User can download a professional PDF report.

#### Day 24: Worker and Queue Hardening

- Status: Complete in code for MVP demo hardening.
- Added sequential pipeline endpoint that wraps long-running steps with retry boundaries.
- Added idempotency key support for research-run creation.
- Added cancellation endpoint and `cancelled` run status.
- Replaced worker idle placeholder with retryable, idempotency-aware pipeline job helpers.
- Redis remains wired in Docker Compose; full queue consumer activation is deferred to CI/deployment hardening.

Deliverable: Long-running research jobs are reliable enough for demos.

#### Day 25: Test Coverage

- Status: Complete in code.
- Added backend readiness and citation verifier tests.
- Added frontend smoke tests with Node's built-in test runner.
- Added worker pipeline retry tests with mocked pipeline client behavior.
- Added a release-check script that runs backend, frontend, worker, Docker, and Compose validation.

Deliverable: Core behavior is covered by automated tests.

#### Day 26: CI/CD

- Status: Complete in code.
- Added GitHub Actions for:
  - Backend lint/type/test
  - Frontend lint/type/build
  - Docker build check
- Added worker unit tests to CI.
- Added environment variable documentation.
- Added deployment notes.

Deliverable: Pull requests and main branch runs are automatically checked.

#### Day 27: Deployment

- Status: Deployment-ready locally; account-backed public deployment pending owner credentials.
- Added production-ready Dockerfile defaults.
- Added Vercel config for the frontend.
- Added Render blueprint starter for backend, worker, PostgreSQL, and Redis.
- Documented production environment variables and verification steps.

Deliverable: Public demo deployment is live.

#### Day 28: Documentation

- Status: Complete in code.
- Finished README with:
  - Product description
  - Architecture diagram
  - Local setup
  - Environment variables
  - API documentation
  - Testing instructions
  - Deployment instructions
- Added `docs/technical-decisions.md`.
- Added `docs/known-limitations.md`.
- Added deployment, launch, demo, and release-checklist docs.

Deliverable: Repository looks professional and easy to evaluate.

#### Day 29: Demo Script and Demo Video

- Status: Demo script complete; video recording pending after public deployment or local screen capture.
- Picked 3 strong research prompts.
- Added a step-by-step demo walkthrough.
- Added a demo QA checklist for:
  - New research request
  - Live progress
  - Report output
  - Citation hover card
  - Source panel
  - PDF export

Deliverable: TraceVerity has a clear product demo.

#### Day 30: Final Polish and Release Candidate

- Status: Release-candidate materials complete.
- Added full local release-check script.
- Added CI workflow.
- Added release checklist.
- Added launch notes summarizing what works and what comes next.
- MVP tag should be created after the final pushed commit passes GitHub Actions.

Deliverable: TraceVerity MVP is complete and ready to share.

## Daily Execution Rhythm

Each day, follow this loop:

1. Define the day’s acceptance criteria.
2. Build the smallest working version.
3. Add tests for the behavior that can break.
4. Run the feature end to end.
5. Update docs or README immediately.
6. Write down blockers and defer non-MVP ideas.

## Priority Order

If time gets tight, protect these features first:

1. Topic to plan.
2. Plan to search queries.
3. Search to parsed sources.
4. Parsed sources to evidence.
5. Evidence to cited report.
6. Citation verification.
7. Report editor.
8. PDF export.
9. Deployment.

Cut or defer these before cutting verification:

- LangGraph orchestration.
- pgvector semantic retrieval.
- Multi-agent mode.
- Browser automation.
- Team collaboration.
- Kubernetes.
- Local model support.

## Recommended MVP Constraints

- Support one authenticated user flow first.
- Support one search provider first.
- Support English-language sources first.
- Support HTML and PDF only.
- Keep reports to 4 to 6 sections.
- Limit source count per run during MVP, for example 8 to 12 sources.
- Limit citation verification to claim-source support checks, not broad factual truth adjudication.
- Make failures visible instead of hiding them.

## Final Definition of Done

TraceVerity is complete for the one-month MVP when:

- Local Docker Compose setup works.
- A user can create a project.
- A user can start a research run.
- The system generates a structured research plan.
- The system searches and stores source metadata.
- The system parses HTML and PDF sources.
- The system extracts structured evidence.
- The system generates a report from evidence.
- Every citation links to a source or chunk.
- Every citation has a verification result.
- The frontend shows live progress.
- The report is editable.
- The source panel is inspectable.
- The PDF export works.
- Tests cover the core pipeline.
- CI passes.
- Deployment is live.
- README, screenshots, and demo video are complete.
