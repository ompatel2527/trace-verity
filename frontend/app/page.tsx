const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function Home() {
  return (
    <main className="shell">
      <section className="workspace">
        <aside className="sidebar">
          <div className="brand">
            <span className="mark">TV</span>
            <div>
              <strong>TraceVerity</strong>
              <p>Research workspace</p>
            </div>
          </div>
          <nav aria-label="Primary navigation">
            <a href="/">Dashboard</a>
            <a href="/">New research</a>
            <a href="/">Sources</a>
          </nav>
        </aside>

        <section className="content">
          <header className="topbar">
            <div>
              <p className="eyebrow">Day 1 scaffold</p>
              <h1>Evidence-grounded research, built one verified claim at a time.</h1>
            </div>
            <a className="health" href={`${apiBaseUrl}/health`}>
              API Health
            </a>
          </header>

          <section className="statusGrid" aria-label="Build status">
            <article>
              <span>01</span>
              <h2>Frontend</h2>
              <p>Next.js App Router shell is ready for the research workflow UI.</p>
            </article>
            <article>
              <span>02</span>
              <h2>Backend</h2>
              <p>FastAPI service exposes the first health endpoint for local checks.</p>
            </article>
            <article>
              <span>03</span>
              <h2>Worker</h2>
              <p>Research worker placeholder is ready for queue integration.</p>
            </article>
          </section>
        </section>
      </section>
    </main>
  );
}
