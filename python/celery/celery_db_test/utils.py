from celery import shared_task
import time

@shared_task
def shared_1():
    print("This will update the async table")
    return "This is the shared task completed"


@shared_task
def segmentation_db():
    print("this will update/create the segmentation db")
    return "Segmentation db operation completed"

@shared_task
def shared_task_test():
    """Return the sum of x and y."""
    print("Starting shared task")
    
    time.sleep(3)

    return "This is task 2 result completed"