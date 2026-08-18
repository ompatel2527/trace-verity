import logging
import time

from traceverity_worker.config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("traceverity.worker")


def main() -> None:
    logger.info("TraceVerity worker started in %s mode", settings.app_env)
    logger.info("Worker is ready for retryable research pipeline jobs via %s", settings.api_base_url)
    while True:
        time.sleep(settings.job_poll_seconds)


if __name__ == "__main__":
    main()
