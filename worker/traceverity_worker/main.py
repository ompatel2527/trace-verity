import logging
import time

from traceverity_worker.config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("traceverity.worker")


def main() -> None:
    logger.info("TraceVerity worker started in %s mode", settings.app_env)
    logger.info("Queue integration begins on Day 2; idling for now")
    while True:
        time.sleep(30)


if __name__ == "__main__":
    main()

