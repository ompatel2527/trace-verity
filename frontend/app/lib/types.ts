export type Project = {
  id: string;
  name: string;
  created_at: string;
  updated_at: string;
};

export type ResearchPlan = {
  id: string;
  research_run_id: string;
  objective: string;
  key_questions: string[];
  search_strategy: string[];
  report_outline: string[];
  evaluation_criteria: string[];
  created_at: string;
  updated_at: string;
};

export type ResearchRun = {
  id: string;
  project_id: string;
  idempotency_key: string | null;
  topic: string;
  status: string;
  created_at: string;
  updated_at: string;
  started_at: string | null;
  completed_at: string | null;
  project: Project;
  plan: ResearchPlan | null;
};

export type ReportSection = {
  id: string;
  research_run_id: string;
  section_index: number;
  title: string;
  content: string;
  status: string;
  created_at: string;
  updated_at: string;
};

export type Citation = {
  id: string;
  research_run_id: string;
  report_section_id: string | null;
  source_id: string | null;
  source_chunk_id: string | null;
  evidence_id: string | null;
  claim_text: string;
  citation_text: string;
  status: string;
  created_at: string;
};

export type Report = {
  sections: ReportSection[];
  citations: Citation[];
};

export type Source = {
  id: string;
  research_run_id: string;
  search_query_id: string | null;
  url: string;
  canonical_url: string;
  title: string;
  source_type: string;
  snippet: string | null;
  publisher: string | null;
  parse_status: string;
  content_type: string | null;
  created_at: string;
};

export type SourceChunk = {
  id: string;
  source_id: string;
  chunk_index: number;
  page_number: number | null;
  text: string;
  char_start: number | null;
  char_end: number | null;
  created_at: string;
};

export type Evidence = {
  id: string;
  research_run_id: string;
  source_chunk_id: string | null;
  claim: string;
  evidence_text: string;
  relevance_score: number;
  confidence: number;
  tags: string[];
  created_at: string;
};

export type SourceReview = {
  sources: Source[];
  chunks: SourceChunk[];
  evidence: Evidence[];
};

export type VerificationResult = {
  id: string;
  citation_id: string;
  status: string;
  reason: string | null;
  checked_at: string;
};

export type VerificationRun = {
  results: VerificationResult[];
};

export type ProgressEvent = {
  step: string;
  status: "complete" | "active" | "pending";
  message: string;
};

export type ExportRecord = {
  id: string;
  research_run_id: string;
  export_type: string;
  status: string;
  file_path: string | null;
  created_at: string;
};
