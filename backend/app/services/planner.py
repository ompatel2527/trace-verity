import json

from openai import OpenAI
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.config import settings
from app.models.research_plan import ResearchPlan
from app.models.research_run import ResearchRun
from app.schemas.research_plan import ResearchPlanDraft

PLANNER_JSON_SCHEMA = {
    "name": "research_plan",
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "required": [
            "objective",
            "key_questions",
            "search_strategy",
            "report_outline",
            "evaluation_criteria",
        ],
        "properties": {
            "objective": {"type": "string"},
            "key_questions": {"type": "array", "items": {"type": "string"}, "minItems": 3},
            "search_strategy": {"type": "array", "items": {"type": "string"}, "minItems": 3},
            "report_outline": {"type": "array", "items": {"type": "string"}, "minItems": 4},
            "evaluation_criteria": {"type": "array", "items": {"type": "string"}, "minItems": 3},
        },
    },
    "strict": True,
}


class PlannerService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_or_replace_plan(self, research_run: ResearchRun) -> ResearchPlan:
        draft = self._draft_plan(research_run.topic)

        if research_run.plan is None:
            plan = ResearchPlan(research_run_id=research_run.id, **draft.model_dump())
            self.db.add(plan)
        else:
            plan = research_run.plan
            for field_name, value in draft.model_dump().items():
                setattr(plan, field_name, value)

        research_run.status = "planned"
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def _draft_plan(self, topic: str) -> ResearchPlanDraft:
        if settings.openai_api_key:
            try:
                return self._draft_with_openai(topic)
            except (json.JSONDecodeError, ValidationError, RuntimeError):
                return self._fallback_plan(topic)
        return self._fallback_plan(topic)

    def _draft_with_openai(self, topic: str) -> ResearchPlanDraft:
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.responses.create(
            model=settings.openai_model,
            input=[
                {
                    "role": "developer",
                    "content": (
                        "Create concise, evidence-seeking research plans for TraceVerity. "
                        "Focus on searchability, source verification, and report structure."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Research topic: {topic}",
                },
            ],
            text={"format": {"type": "json_schema", **PLANNER_JSON_SCHEMA}},
        )
        output_text = getattr(response, "output_text", None)
        if not output_text:
            raise RuntimeError("OpenAI response did not include output_text")
        return ResearchPlanDraft.model_validate_json(output_text)

    def _fallback_plan(self, topic: str) -> ResearchPlanDraft:
        concise_topic = topic.strip().rstrip(".")
        return ResearchPlanDraft(
            objective=f"Develop an evidence-grounded answer to: {concise_topic}.",
            key_questions=[
                f"What are the most important facts and definitions related to {concise_topic}?",
                f"What credible evidence supports or challenges claims about {concise_topic}?",
                f"What are the practical implications, risks, and limitations of {concise_topic}?",
            ],
            search_strategy=[
                f"{concise_topic} overview evidence",
                f"{concise_topic} academic research",
                f"{concise_topic} implementation risks limitations",
            ],
            report_outline=[
                "Executive Summary",
                "Background and Context",
                "Key Findings",
                "Evidence Review",
                "Risks and Limitations",
                "Conclusion",
            ],
            evaluation_criteria=[
                "Prefer primary or authoritative sources over derivative summaries.",
                "Keep claims traceable to source metadata or quoted evidence.",
                "Flag uncertainty, disagreement, and missing evidence explicitly.",
            ],
        )

