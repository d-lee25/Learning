
#from typing import List, Dict

import logging
from mt3_common.enums import AsyncTaskType

from sqlalchemy import select#, insert
from mt3_common.database import async_session
from polling_redis_util import TaskUtil
from mt3_common.schemas.async_task import AsyncTaskCreate, AsyncTaskUpdate
from mt3_common.schemas import (
    # SegmentCreate,
    # SegmentBulkUpdate,
    # TranslationCreate,
    ClassificationCreate
)
from mt3_common.models import (
    # Segment,
    Summarization,
    AsyncTask,
)


# Logger setup
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())

task_util = TaskUtil()


def check_asynctable(task_id):
    async_session() as db:
        async_result = await db.execute(
            select(AsyncTask).where(AsyncTask.task_id == task_id)
        )
        async_task = async_result.scalar_one_or_none()
        if not async_task:
            async_task = False
        return async_task


def update_asynctable(async_task, task_id, status, error_message=None):
    task_result = AsyncTaskUpdate(
        async_task=async_task,
        task_id=task_id,
        status=status,
        error_message=error_message,
    )

    for k, v in task_result.model_dump(exclude_unset=True).items():
        setattr(async_task, k, v)
    # get db session
    async with async_session() as db:
        await db.commit()
        await db.refresh(async_task)
    logger.info(
        f"Completed updating status {status} to asynctable for task_id {task_id}"
    )


async def create_asynctable(
    task_id, task_type, status, attachment_id, error_message=None
):
    task_result = AsyncTaskCreate(
        task_id=task_id,
        task_type=task_type,
        status=status,
        related_attachment_id=attachment_id,
        error_message=error_message,
    )
    logger.info(f"******Creating asynctask record with PENDING {task_result}")
    async with async_session() as db:
        db_task = AsyncTask(**task_result.model_dump())
        db.add(db_task)
        await db.commit()
        await db.refresh(db_task)
        logger.info(f"Completed updating PENDING async table {db_task}")


async def create_record(task_name, result):
    """
    Create record for database
    """
    async with async_session() as db:
        match task_name:
            case AsyncTaskType.EXTRACTION.value:
                # no records created for extraction
                pass

            case AsyncTaskType.SEGMENTATION.value:  # maybe add a new value here
                # segment needs to check for first iteration or second -- after lid/translation
                if result.get("worker") == 2:
                    return await handle_segmentation(db, result)
                else:
                    return await handle_segmentation_post(db, result)

            case AsyncTaskType.LANGUAGE_IDENTIFICATION.value:
                return await handle_lang_id(db, result)

            case AsyncTaskType.TRANSLATION.value:
                return await handle_translation(db, result)

            case AsyncTaskType.SUMMARIZATION.value:
                return await handle_summarization(db, result)

            case AsyncTaskType.CLASSIFICATION.value:
                return await handle_classification(db, result)

            case AsyncTaskType.NER.value:
                pass

            case AsyncTaskType.KEYPHRASE.value:
                pass


async def handle_segmentation(db, result):
    # Result --> result.result =  {"worker": "segment-worker", "worker_order": int, "results": [SegmentCreate()]}
    # segment_result = result.get("results")
    # if not isinstance(segment_result, List[SegmentCreate]):
    #     raise ValueError(f"Wrong segment format provided {segment_result}")
    # segment_list = [segment.model_dump() for segment in segment_result]
    # async with async_session() as db:
    #     stmt = insert(Segment).values(segment_list)
    #     db.execute(stmt)
    #     await db.commit()
    #     logger.info("Completed updating Segments")
    pass


async def handle_lang_id(db, result):
    # Result --> result.result = {"worker": language, "worker_order": int, "results":{"lid_segments": List[SegmentBulkUpdate()] , "model_name": str, "errors": str}}
    # language_result = result.get("results")
    # lang_segments = language_result.get("lid_segments")
    # if not isinstance(lang_segments, List[SegmentBulkUpdate]):
    #     raise ValueError(
    #         f"Wrong format of language id returned for segment bulk update {type(lang_segments)}"
    #     )

    # for lang in lang_segments:
    #     pass
    pass


async def handle_translation(db, result):
    # translation = []
    # tid = result.task_id
    # translations = result.result
    # for translation in translations:
    #     payload = TranslationCreate(
    #         task_id=tid, translated_text=translation.get("translated_text")
    #     )
    pass


async def handle_segmentation_post(db):
    pass


async def handle_summarization(db, result):
    # Result --> result.result = {"worker": summarization-worker, "results": {"task_id": str, "modelname": str, "summarized_text": str}}
    summary_result = result.get("results")
    payload = Summarization(**summary_result)
    db.add(payload)
    db.commit()
    db.refesh(payload)
    return payload


async def handle_classification(db, result):
    # Result --> result.result = {"worker": str, "results": []}
    # Need to change classification output
    classification_result = result.get("results")
    for classification in classification_result:
        db_classification = ClassificationCreate(**classification.model_dump())
        db.add(db_classification)
        await db.commit()
        await db.refresh(db_classification)
        return db_classification

async def handle_keyphrase(db):
    pass


async def handle_ner(db):
    pass
