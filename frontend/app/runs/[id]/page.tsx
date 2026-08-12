"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { buildReport, getReport, getResearchRun } from "../../lib/api";
import { formatDateTime } from "../../lib/format";
import type { Report, ResearchRun } from "../../lib/types";

export default function ResearchRunPage() {
  const params = useParams<{ id: string }>();
  const [run, setRun] = useState<ResearchRun | null>(null);
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [working, setWorking] = useState(false);

  useEffect(() => {
    getResearchRun(params.id)
      .then(setRun)
      .catch((err: Error) => setError(err.message));
    getReport(params.id)
      .then(setReport)
      .catch(() => setReport(null));
  }, [params.id]);

  async function createReport() {
    setWorking(true);
    setError(null);
    try {
      setReport(await buildReport(params.id));
      setRun(await getResearchRun(params.id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not build report");
    } finally {
      setWorking(false);
    }
  }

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
          <button className="primaryButton" disabled={working} onClick={createReport}>
            {working ? "Building" : "Build Report"}
          </button>
        </header>

        {error ? <p className="notice errorNotice">{error}</p> : null}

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

            <article className="panel">
              <div className="panelHeader">
                <h2>Plan</h2>
                <span>{run.plan ? `${run.plan.report_outline.length} sections` : "Pending"}</span>
              </div>
              {run.plan ? (
                <ol className="compactList">
                  {run.plan.report_outline.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ol>
              ) : (
                <p className="notice">No plan stored.</p>
              )}
            </article>
          </section>
        ) : null}

        <section className="panel reportPanel">
          <div className="panelHeader">
            <h2>Report</h2>
            <span>{report ? `${report.sections.length} sections` : "Not built"}</span>
          </div>
          {report ? (
            <div className="sectionStack">
              {report.sections.map((section) => (
                <article className="reportSection" key={section.id}>
                  <h3>{section.title}</h3>
                  <p>{section.content}</p>
                </article>
              ))}
            </div>
          ) : (
            <p className="notice">No report sections stored.</p>
          )}
        </section>
      </section>
    </main>
  );
}

