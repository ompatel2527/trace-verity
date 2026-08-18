import json
import logging
from dataclasses import dataclass
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from traceverity_worker.config import settings

logger = logging.getLogger("traceverity.worker.jobs")


class PipelineJobError(RuntimeError):
    pass


@dataclass(frozen=True)
class ResearchPipelineJob:
    research_run_id: str
    idempotency_key: str
    user_email: str = settings.traceverity_worker_email


class PipelineClient:
    def __init__(self, api_base_url: str = settings.api_base_url) -> None:
        self.api_base_url = api_base_url.rstrip("/")

    def run_pipeline(self, job: ResearchPipelineJob) -> dict:
        return self._post(f"/research-runs/{job.research_run_id}/pipeline", job)

    def cancel_pipeline(self, job: ResearchPipelineJob) -> dict:
        return self._post(f"/research-runs/{job.research_run_id}/cancel", job)

    def _post(self, path: str, job: ResearchPipelineJob) -> dict:
        request = Request(
            f"{self.api_base_url}{path}",
            data=b"{}",
            headers={
                "Content-Type": "application/json",
                "Idempotency-Key": job.idempotency_key,
                "X-TraceVerity-User-Email": job.user_email,
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8")
            raise PipelineJobError(f"API returned {exc.code}: {detail}") from exc
        except URLError as exc:
            raise PipelineJobError(str(exc)) from exc


def run_with_retries(job: ResearchPipelineJob, client: PipelineClient | None = None) -> dict:
    pipeline_client = client or PipelineClient()
    last_error: Exception | None = None
    for attempt in range(1, settings.max_job_attempts + 1):
        try:
            logger.info(
                "Running research pipeline job run_id=%s attempt=%s",
                job.research_run_id,
                attempt,
            )
            return pipeline_client.run_pipeline(job)
        except PipelineJobError as exc:
            last_error = exc
            if attempt < settings.max_job_attempts:
                sleep(settings.job_retry_backoff_seconds * attempt)
    raise PipelineJobError("Research pipeline job exhausted retry attempts") from last_error
