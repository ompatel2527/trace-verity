import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const dashboard = readFileSync(new URL("../app/page.tsx", import.meta.url), "utf8");
const runDetail = readFileSync(new URL("../app/runs/[id]/page.tsx", import.meta.url), "utf8");
const apiClient = readFileSync(new URL("../app/lib/api.ts", import.meta.url), "utf8");

test("dashboard exposes the primary research workflow", () => {
  assert.match(dashboard, /Research Runs/);
  assert.match(dashboard, /New Research/);
  assert.match(dashboard, /emptyState/);
});

test("run detail exposes final MVP controls", () => {
  assert.match(runDetail, /Run Pipeline/);
  assert.match(runDetail, /Cancel Run/);
  assert.match(runDetail, /Export PDF/);
  assert.match(runDetail, /ProgressTimeline/);
  assert.match(runDetail, /SourcesPanel/);
  assert.match(runDetail, /CitationPanel/);
});

test("api client sends workspace auth identity", () => {
  assert.match(apiClient, /X-TraceVerity-User-Email/);
  assert.match(apiClient, /TRACEVERITY_USER_EMAIL/);
  assert.match(apiClient, /exportDownloadUrl/);
});
