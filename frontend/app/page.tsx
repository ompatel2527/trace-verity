"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { listResearchRuns } from "./lib/api";
import { formatDateTime } from "./lib/format";
import type { ResearchRun } from "./lib/types";

export default function DashboardPage() {
  const [runs, setRuns] = useState<ResearchRun[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listResearchRuns()
      .then(setRuns)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const counts = useMemo(
    () => ({
      total: runs.length,
      verified: runs.filter((run) => run.status === "verified").length,
      active: runs.filter((run) => !["verified", "failed"].includes(run.status)).length,
    }),
    [runs]
  );

  return (
    <main className="appShell">
      <Sidebar />
      <section className="mainPane">
        <header className="pageHeader">
          <div>
            <p className="eyebrow">Dashboard</p>
            <h1>Research Runs</h1>
          </div>
          <Link className="primaryButton" href="/research/new">
            New Research
          </Link>
        </header>

        <section className="metricGrid" aria-label="Research run metrics">
          <Metric label="Total" value={counts.total} />
          <Metric label="Active" value={counts.active} />
          <Metric label="Verified" value={counts.verified} />
        </section>

        <section className="panel">
          <div className="panelHeader">
            <h2>Recent Runs</h2>
            <span>{loading ? "Loading" : `${runs.length} shown`}</span>
          </div>

          {error ? <p className="notice errorNotice">API unavailable: {error}</p> : null}
          {loading ? <p className="notice">Loading recent research runs.</p> : null}
          {!loading && !error && runs.length === 0 ? (
            <div className="emptyState">
              <strong>No research runs yet</strong>
              <p>Create your first workspace to start collecting sources and grounded citations.</p>
              <Link className="secondaryButton" href="/research/new">
                New Research
              </Link>
            </div>
          ) : null}

          <div className="runList">
            {runs.map((run) => (
              <Link className="runRow" href={`/runs/${run.id}`} key={run.id}>
                <div>
                  <strong>{run.topic}</strong>
                  <p>{run.project.name}</p>
                </div>
                <span className={`statusPill status-${run.status}`}>{run.status}</span>
                <time>{formatDateTime(run.created_at)}</time>
              </Link>
            ))}
          </div>
        </section>
      </section>
    </main>
  );
}

function Sidebar() {
  return (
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
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <article className="metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}
