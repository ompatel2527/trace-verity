# Demo Script

## Demo Goal

Show that TraceVerity can turn a research topic into a plan, inspectable sources, evidence-backed citations, an editable report, and a downloadable PDF.

## Strong Demo Prompts

Use one of these prompts:

```text
How should AI research assistants verify citations before publishing generated reports?
```

```text
What are the practical risks and safeguards for using AI agents in enterprise research workflows?
```

```text
How can automated evidence extraction improve due diligence research?
```

## Walkthrough

1. Start the stack with `docker compose up --build`.
2. Open `http://localhost:3000`.
3. Click `New Research`.
4. Enter a project name and one demo prompt.
5. Open the run detail page.
6. Click `Run Pipeline`.
7. Point out the progress timeline.
8. Review report sections and edit one paragraph.
9. Open the source panel and show source metadata.
10. Review citation cards and verification statuses.
11. Click `Export PDF`.
12. Open the downloaded report.

## Suggested Voiceover

TraceVerity is a research workspace focused on traceability. It does not just generate prose. It creates a plan, stores sources, extracts evidence, links citations to source chunks, verifies that linkage, and exports the final report.

## Demo Checklist

- Backend health endpoint returns `ok`.
- Dashboard loads without API errors.
- A research run can be created.
- Pipeline completes or visible failures are shown.
- Report editor contains sections.
- Sources and citations are inspectable.
- PDF export downloads successfully.
