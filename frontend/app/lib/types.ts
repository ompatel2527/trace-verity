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

