import { sha256 } from "@noble/hashes/sha2.js";
import { bytesToHex } from "@noble/hashes/utils.js";
import type { ExportRecord, Report, ResearchRun, SourceReview, VerificationRun } from "./types";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
export const TRACEVERITY_USER_EMAIL =
  process.env.NEXT_PUBLIC_TRACEVERITY_USER_EMAIL ?? "demo@traceverity.local";
const TRACEVERITY_USER_NAME = process.env.NEXT_PUBLIC_TRACEVERITY_USER_NAME ?? "TraceVerity Demo";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-TraceVerity-User-Email": TRACEVERITY_USER_EMAIL,
      "X-TraceVerity-User-Name": TRACEVERITY_USER_NAME,
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function authQuery(): string {
  return new URLSearchParams({ user_email: TRACEVERITY_USER_EMAIL }).toString();
}

export function listResearchRuns(): Promise<ResearchRun[]> {
  return request<ResearchRun[]>("/research-runs");
}

export function createResearchRun(topic: string, projectName: string): Promise<ResearchRun> {
  // The API caps keys at 120 characters. Truncating the input loses topic differences.
  const input = new TextEncoder().encode(JSON.stringify([projectName, topic]));
  // Use the same SHA-256 key on HTTPS and HTTP development hosts without SubtleCrypto.
  const key = bytesToHex(sha256(input));

  return request<ResearchRun>("/research-runs", {
    method: "POST",
    body: JSON.stringify({
      idempotency_key: key,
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

export function runPipeline(id: string): Promise<ResearchRun> {
  return request<ResearchRun>(`/research-runs/${id}/pipeline`, { method: "POST" });
}

export function cancelResearchRun(id: string): Promise<ResearchRun> {
  return request<ResearchRun>(`/research-runs/${id}/cancel`, { method: "POST" });
}

export function exportPdf(id: string): Promise<ExportRecord> {
  return request<ExportRecord>(`/research-runs/${id}/exports/pdf`, { method: "POST" });
}

export function exportDownloadUrl(researchRunId: string, exportId: string): string {
  return `${API_BASE_URL}/research-runs/${researchRunId}/exports/${exportId}/download?${authQuery()}`;
}
