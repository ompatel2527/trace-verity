"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import {
  API_BASE_URL,
  authQuery,
  buildReport,
  cancelResearchRun,
  exportDownloadUrl,
  exportPdf,
  getReport,
  getResearchRun,
  getSourceReview,
  runPipeline,
  updateReportSection,
  verifyCitations,
} from "../../lib/api";
import { formatDateTime } from "../../lib/format";
import type {
  Citation,
  ProgressEvent,
  Report,
  ResearchRun,
  SourceReview,
  VerificationRun,
} from "../../lib/types";

export default function ResearchRunPage() {
  const params = useParams<{ id: string }>();
  const [run, setRun] = useState<ResearchRun | null>(null);
  const [report, setReport] = useState<Report | null>(null);
  const [sourceReview, setSourceReview] = useState<SourceReview | null>(null);
  const [verification, setVerification] = useState<VerificationRun | null>(null);
  const [progress, setProgress] = useState<ProgressEvent[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [working, setWorking] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    refreshRun(params.id, setRun, setReport, setSourceReview, setError).finally(() =>
      setLoading(false)
    );
  }, [params.id]);

  useEffect(() => {
    const events = new EventSource(
      `${API_BASE_URL}/research-runs/${params.id}/events?${authQuery()}`
    );
    events.addEventListener("progress", (event) => {
      setProgress((current) => mergeProgress(current, JSON.parse(event.data) as ProgressEvent));
    });
    events.addEventListener("status", () => {
      getResearchRun(params.id).then(setRun).catch(() => undefined);
    });
    events.onerror = () => events.close();
    return () => events.close();
  }, [params.id]);

  async function createReport() {
    setWorking("report");
    setError(null);
    try {
      setReport(await buildReport(params.id));
      await refreshRun(params.id, setRun, setReport, setSourceReview, setError);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not build report");
    } finally {
      setWorking(null);
    }
  }

  async function verify() {
    setWorking("verify");
    setError(null);
    try {
      setVerification(await verifyCitations(params.id));
      await refreshRun(params.id, setRun, setReport, setSourceReview, setError);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not verify citations");
    } finally {
      setWorking(null);
    }
  }

  async function runAll() {
    setWorking("pipeline");
    setError(null);
    try {
      setRun(await runPipeline(params.id));
      await refreshRun(params.id, setRun, setReport, setSourceReview, setError);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not run research pipeline");
    } finally {
      setWorking(null);
    }
  }

  async function cancel() {
    setWorking("cancel");
    setError(null);
    try {
      setRun(await cancelResearchRun(params.id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not cancel research run");
    } finally {
      setWorking(null);
    }
  }

  async function downloadPdf() {
    setWorking("export");
    setError(null);
    try {
      const createdExport = await exportPdf(params.id);
      window.open(exportDownloadUrl(params.id, createdExport.id), "_blank", "noopener,noreferrer");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not export PDF");
    } finally {
      setWorking(null);
    }
  }

  const citationsBySection = useMemo(() => groupCitations(report?.citations ?? []), [report]);

  return (
    <main className="appShell">
      <aside className="sidebar">
        <Link className="brand" href="/">
          <span className="mark">TV</span>
          <div>
            <strong>TraceVerity</strong>
            <p>Research workspace</p>
          </div>
        </Link>
        <nav aria-label="Primary navigation">
          <Link href="/">Dashboard</Link>
          <Link href="/research/new">New Research</Link>
          <Link href="/projects/default">Projects</Link>
        </nav>
      </aside>

      <section className="mainPane">
        <header className="pageHeader">
          <div>
            <p className="eyebrow">Research Run</p>
            <h1>{run?.topic ?? "Loading"}</h1>
          </div>
          <div className="buttonCluster">
            <button
              className="secondaryButton"
              disabled={working !== null || !run || ["verified", "cancelled"].includes(run.status)}
              onClick={cancel}
            >
              {working === "cancel" ? "Cancelling" : "Cancel Run"}
            </button>
            <button className="secondaryButton" disabled={working !== null} onClick={runAll}>
              {working === "pipeline" ? "Running" : "Run Pipeline"}
            </button>
            <button className="secondaryButton" disabled={working !== null} onClick={verify}>
              {working === "verify" ? "Verifying" : "Verify"}
            </button>
            <button className="secondaryButton" disabled={working !== null} onClick={downloadPdf}>
              {working === "export" ? "Exporting" : "Export PDF"}
            </button>
            <button className="primaryButton" disabled={working !== null} onClick={createReport}>
              {working === "report" ? "Building" : "Build Report"}
            </button>
          </div>
        </header>

        {error ? <p className="notice errorNotice">{error}</p> : null}

        {loading ? <LoadingState label="Loading research workspace" /> : null}

        {run ? (
          <section className="detailGrid">
            <article className="panel">
              <div className="panelHeader">
                <h2>Status</h2>
                <span className={`statusPill status-${run.status}`}>{run.status}</span>
              </div>
              <dl className="detailList">
                <div>
                  <dt>Project</dt>
                  <dd>{run.project.name}</dd>
                </div>
                <div>
                  <dt>Created</dt>
                  <dd>{formatDateTime(run.created_at)}</dd>
                </div>
              </dl>
            </article>

            <ProgressTimeline progress={progress} run={run} />
          </section>
        ) : !loading ? (
          <EmptyState
            actionHref="/"
            actionLabel="Back to Dashboard"
            message="This research run could not be found in your workspace."
            title="Run unavailable"
          />
        ) : null}

        <section className="workGrid">
          <section className="panel reportPanel">
            <div className="panelHeader">
              <h2>Report Editor</h2>
              <span>{report ? `${report.sections.length} sections` : "Not built"}</span>
            </div>
            {report ? (
              <div className="sectionStack">
                {report.sections.map((section) => (
                  <EditableSection
                    citations={citationsBySection.get(section.id) ?? []}
                    key={section.id}
                    onSaved={(updated) =>
                      setReport({
                        sections: report.sections.map((item) =>
                          item.id === updated.id ? updated : item
                        ),
                        citations: report.citations,
                      })
                    }
                    researchRunId={params.id}
                    section={section}
                  />
                ))}
              </div>
            ) : (
              <EmptyState
                actionLabel="Build Report"
                message="Generate the first editable draft once planning and source collection are ready."
                onAction={createReport}
                title="No report yet"
              />
            )}
          </section>

          <aside className="sideStack">
            <SourcesPanel sourceReview={sourceReview} />
            <CitationPanel
              citations={report?.citations ?? []}
              sourceReview={sourceReview}
              verification={verification}
            />
          </aside>
        </section>
      </section>
    </main>
  );
}

function LoadingState({ label }: { label: string }) {
  return (
    <section className="panel loadingState" aria-live="polite">
      <span />
      <p>{label}</p>
    </section>
  );
}

function EmptyState({
  actionHref,
  actionLabel,
  message,
  onAction,
  title,
}: {
  actionHref?: string;
  actionLabel: string;
  message: string;
  onAction?: () => void;
  title: string;
}) {
  return (
    <div className="emptyState">
      <strong>{title}</strong>
      <p>{message}</p>
      {actionHref ? (
        <Link className="secondaryButton" href={actionHref}>
          {actionLabel}
        </Link>
      ) : (
        <button className="secondaryButton" onClick={onAction}>
          {actionLabel}
        </button>
      )}
    </div>
  );
}

async function refreshRun(
  id: string,
  setRun: (run: ResearchRun) => void,
  setReport: (report: Report | null) => void,
  setSourceReview: (sourceReview: SourceReview | null) => void,
  setError: (error: string | null) => void
) {
  try {
    setRun(await getResearchRun(id));
    setReport(await getReport(id).catch(() => null));
    setSourceReview(await getSourceReview(id).catch(() => null));
  } catch (err) {
    setError(err instanceof Error ? err.message : "Could not load research run");
  }
}

function ProgressTimeline({ progress, run }: { progress: ProgressEvent[]; run: ResearchRun }) {
  const fallback: ProgressEvent[] = [
    { step: "planning", status: run.plan ? "complete" : "active", message: "Research plan created" },
    { step: "searching", status: "pending", message: "Search queries generated" },
    { step: "fetching", status: "pending", message: "Candidate sources stored" },
    { step: "parsing", status: "pending", message: "Source chunks parsed" },
    { step: "extracting_evidence", status: "pending", message: "Evidence records extracted" },
    { step: "writing_report", status: run.status === "reported" ? "complete" : "pending", message: "Report sections drafted" },
    { step: "verifying_citations", status: run.status === "verified" ? "complete" : "pending", message: "Citation verification completed" },
  ];
  const items = progress.length > 0 ? progress : fallback;
  return (
    <article className="panel">
      <div className="panelHeader">
        <h2>Progress</h2>
        <span>{items.filter((item) => item.status === "complete").length}/{items.length}</span>
      </div>
      <ol className="timeline">
        {items.map((item) => (
          <li className={`timelineItem timeline-${item.status}`} key={item.step}>
            <span />
            <div>
              <strong>{labelize(item.step)}</strong>
              <p>{item.message}</p>
            </div>
          </li>
        ))}
      </ol>
    </article>
  );
}

function EditableSection({
  citations,
  onSaved,
  researchRunId,
  section,
}: {
  citations: Citation[];
  onSaved: (section: Report["sections"][number]) => void;
  researchRunId: string;
  section: Report["sections"][number];
}) {
  const [title, setTitle] = useState(section.title);
  const [content, setContent] = useState(section.content);
  const [saving, setSaving] = useState(false);

  async function save() {
    setSaving(true);
    try {
      onSaved(await updateReportSection(researchRunId, section.id, { title, content }));
    } finally {
      setSaving(false);
    }
  }

  return (
    <article className="reportSection">
      <input
        aria-label="Section title"
        className="sectionTitleInput"
        onChange={(event) => setTitle(event.target.value)}
        value={title}
      />
      <textarea
        aria-label="Section content"
        className="sectionEditor"
        onChange={(event) => setContent(event.target.value)}
        rows={8}
        value={content}
      />
      <div className="sectionFooter">
        <div className="citationBadgeRow">
          {citations.slice(0, 5).map((citation, index) => (
            <span className="citationBadge" key={citation.id} title={citation.citation_text}>
              [{index + 1}]
            </span>
          ))}
        </div>
        <button className="secondaryButton" disabled={saving} onClick={save}>
          {saving ? "Saving" : "Save"}
        </button>
      </div>
    </article>
  );
}

function SourcesPanel({ sourceReview }: { sourceReview: SourceReview | null }) {
  const sources = sourceReview?.sources ?? [];
  return (
    <section className="panel">
      <div className="panelHeader">
        <h2>Sources</h2>
        <span>{sources.length}</span>
      </div>
      <div className="sourceList">
        {sources.slice(0, 8).map((source) => (
          <article className="sourceItem" key={source.id}>
            <strong>{source.title}</strong>
            <p>{source.publisher ?? source.source_type} · {source.parse_status}</p>
            <a href={source.url} rel="noreferrer" target="_blank">
              Open source
            </a>
          </article>
        ))}
        {sources.length === 0 ? <p className="notice">No sources stored.</p> : null}
      </div>
    </section>
  );
}

function CitationPanel({
  citations,
  sourceReview,
  verification,
}: {
  citations: Citation[];
  sourceReview: SourceReview | null;
  verification: VerificationRun | null;
}) {
  const evidenceById = new Map(sourceReview?.evidence.map((item) => [item.id, item]) ?? []);
  const verificationByCitation = new Map(
    verification?.results.map((item) => [item.citation_id, item]) ?? []
  );

  return (
    <section className="panel">
      <div className="panelHeader">
        <h2>Citations</h2>
        <span>{citations.length}</span>
      </div>
      <div className="citationCardList">
        {citations.slice(0, 10).map((citation, index) => {
          const evidence = citation.evidence_id ? evidenceById.get(citation.evidence_id) : null;
          const result = verificationByCitation.get(citation.id);
          return (
            <article className="citationCard" key={citation.id}>
              <div className="citationCardTop">
                <strong>[{index + 1}] {citation.status}</strong>
                <span>{result?.status ?? "unverified"}</span>
              </div>
              <p>{citation.claim_text}</p>
              <small>{evidence?.evidence_text ?? citation.citation_text}</small>
            </article>
          );
        })}
        {citations.length === 0 ? <p className="notice">No citations stored.</p> : null}
      </div>
    </section>
  );
}

function groupCitations(citations: Citation[]) {
  const grouped = new Map<string, Citation[]>();
  for (const citation of citations) {
    if (!citation.report_section_id) {
      continue;
    }
    grouped.set(citation.report_section_id, [
      ...(grouped.get(citation.report_section_id) ?? []),
      citation,
    ]);
  }
  return grouped;
}

function mergeProgress(current: ProgressEvent[], incoming: ProgressEvent) {
  const next = current.filter((item) => item.step !== incoming.step);
  next.push(incoming);
  return next;
}

function labelize(value: string) {
  return value.replaceAll("_", " ");
}
