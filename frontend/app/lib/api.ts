import type { Report, ResearchRun, SourceReview, VerificationRun } from "./types";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function listResearchRuns(): Promise<ResearchRun[]> {
  return request<ResearchRun[]>("/research-runs");
}

export function createResearchRun(topic: string, projectName: string): Promise<ResearchRun> {
  return request<ResearchRun>("/research-runs", {
    method: "POST",
    body: JSON.stringify({
      topic,
      project_name: projectName,
    }),
  });
}

export function getResearchRun(id: string): Promise<ResearchRun> {
  return request<ResearchRun>(`/research-runs/${id}`);
}

export function planResearchRun(id: string): Promise<ResearchRun["plan"]> {
  return request<ResearchRun["plan"]>(`/research-runs/${id}/plan`, { method: "POST" });
}

export function buildReport(id: string): Promise<Report> {
  return request<Report>(`/research-runs/${id}/report`, { method: "POST" });
}

export function getReport(id: string): Promise<Report> {
  return request<Report>(`/research-runs/${id}/report`);
}

export function updateReportSection(
  researchRunId: string,
  sectionId: string,
  payload: { title?: string; content?: string }
): Promise<Report["sections"][number]> {
  return request<Report["sections"][number]>(
    `/research-runs/${researchRunId}/report-sections/${sectionId}`,
    {
      method: "PATCH",
      body: JSON.stringify(payload),
    }
  );
}

export function getSourceReview(id: string): Promise<SourceReview> {
  return request<SourceReview>(`/research-runs/${id}/sources`);
}

export function verifyCitations(id: string): Promise<VerificationRun> {
  return request<VerificationRun>(`/research-runs/${id}/verify`, { method: "POST" });
}
