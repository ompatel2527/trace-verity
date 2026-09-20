import unittest
from unittest.mock import Mock, patch

from traceverity_worker.jobs import PipelineJobError, ResearchPipelineJob, run_with_retries


class WorkerJobTests(unittest.TestCase):
    def test_run_with_retries_returns_successful_pipeline_result(self) -> None:
        client = Mock()
        client.run_pipeline.return_value = {"id": "run-1", "status": "verified"}
        job = ResearchPipelineJob(research_run_id="run-1", idempotency_key="job-1")

        result = run_with_retries(job, client)

        self.assertEqual(result["status"], "verified")
        client.run_pipeline.assert_called_once_with(job)

    def test_run_with_retries_retries_transient_pipeline_errors(self) -> None:
        client = Mock()
        client.run_pipeline.side_effect = [
            PipelineJobError("temporary outage"),
            {"id": "run-1", "status": "verified"},
        ]
        job = ResearchPipelineJob(research_run_id="run-1", idempotency_key="job-1")

        with patch("traceverity_worker.jobs.sleep") as sleep:
            result = run_with_retries(job, client)

        self.assertEqual(result["status"], "verified")
        self.assertEqual(client.run_pipeline.call_count, 2)
        sleep.assert_called_once()


if __name__ == "__main__":
    unittest.main()
