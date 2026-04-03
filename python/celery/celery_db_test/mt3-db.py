import os
from celery.utils.log import get_task_logger
from mt3_common.bg import get_celery     # pylint: disable=import-error

from mt3_common.enums import AsyncTaskType, AsyncTaskStatus, SegmentType
from mt3_common.schemas import (
    AsyncTaskCreate,
    AsyncTaskUpdate,
    KeyphraseCreate
)


celery_app = get_celery()
logger = get_task_logger(__name__)
celery_app.conf.task_routes={
    'celery_app.segment-create': {'queue': 'db-queue'},
    'celery_app.upsegment-update': {'queue': 'db-queue'},
    'celery_app.asynctable-update': {'queue': 'db-queue'}
}
celery_app.conf.task_track_started=True

REQUIRED_ENV_VARS = ["TASK_URL", "SEGMENT_URL"]
for var in REQUIRED_ENV_VARS:
    if not os.environ.get(var):
        logger.error(f"Environment variable {var} is not set.")
        raise EnvironmentError(f"Missing required environment variable: {var}")


@celery_app.task(
    name="segment-db",
    bind=True,
    max_retries=2,
    default_retry_delay=5,
    acks_late=True,
)
def segment_db(self, result):
    pass