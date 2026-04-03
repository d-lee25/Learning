from celery import chain, Celery
from celery_1 import task_1
from celery_2 import task_2
from utils import shared_1, segmentation_db, shared_task_test

app = Celery('myapp')
app.autodiscover_tasks()
workflow = chain(
    task_1.s().set(link=shared_task_test.s()),  # after "add" succeeds -> call notify_completion
    task_2.s().set(link=segmentation_db.s())
)

if __name__ == "__main__":
    print("start processing")
    a = workflow.apply_async()

    print(f'This is the task {a}')

