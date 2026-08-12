"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";

import { createResearchRun, planResearchRun } from "../../lib/api";

export default function NewResearchPage() {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [projectName, setProjectName] = useState("TraceVerity Research");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const run = await createResearchRun(topic, projectName);
      await planResearchRun(run.id);
      router.push(`/runs/${run.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create research run");
    } finally {
      setSubmitting(false);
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

      <section className="mainPane narrowPane">
        <header className="pageHeader">
          <div>
            <p className="eyebrow">New Research</p>
            <h1>Create Run</h1>
          </div>
          <Link className="secondaryButton" href="/">
            Cancel
          </Link>
        </header>

        <form className="formPanel" onSubmit={submit}>
          <label>
            <span>Project</span>
            <input
              value={projectName}
              onChange={(event) => setProjectName(event.target.value)}
              required
              maxLength={160}
            />
          </label>

          <label>
            <span>Topic</span>
            <textarea
              value={topic}
              onChange={(event) => setTopic(event.target.value)}
              required
              minLength={3}
              maxLength={4000}
              rows={7}
              placeholder="Example: How should AI research systems verify citations?"
            />
          </label>

          {error ? <p className="notice errorNotice">{error}</p> : null}

          <button className="primaryButton" disabled={submitting || topic.trim().length < 3}>
            {submitting ? "Creating" : "Create Run"}
          </button>
        </form>
      </section>
    </main>
  );
}

