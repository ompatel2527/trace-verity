import Link from "next/link";

export default function ProjectPage() {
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
            <p className="eyebrow">Project</p>
            <h1>Default Project</h1>
          </div>
          <Link className="primaryButton" href="/research/new">
            New Research
          </Link>
        </header>
        <section className="panel">
          <div className="panelHeader">
            <h2>Project Runs</h2>
            <span>Dashboard linked</span>
          </div>
          <p className="notice">Project-specific filtering arrives with the authenticated workspace.</p>
        </section>
      </section>
    </main>
  );
}

